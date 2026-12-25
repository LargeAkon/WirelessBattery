# -*- coding: utf-8 -*-
"""安装器与主程序共用的快捷方式、路径解析与卸载逻辑。

注意：此模块同时被 `installer/setup.py` 和 `app/main.py --uninstall` 复用，
保持零 Qt 导入（仅在弹窗确认时按需传入或延迟导入），不引入 hashlib / random。
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import json
import os
import shutil
import subprocess
import sys
import tempfile
import winreg
from pathlib import Path

from version import APP_NAME, DISPLAY_NAME, APP_VERSION, PUBLISHER

EXE_NAME = "WirelessBattery.exe"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
UNINSTALL_KEY = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_NAME}"
_CREATE_NO_WINDOW = 0x08000000

_CSIDL_DESKTOPDIRECTORY = 0x0010
_CSIDL_PROGRAMS = 0x0002


def _shell_folder(csidl: int, fallback: Path) -> Path:
    """用 Win32 SHGetFolderPathW 获取真实系统目录（兼容 OneDrive 重定向桌面）。"""
    if sys.platform != "win32":
        return fallback
    try:
        shell32 = ctypes.windll.shell32
        buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
        hr = shell32.SHGetFolderPathW(None, csidl, None, 0, buf)
        if hr == 0 and buf.value:
            return Path(buf.value)
    except Exception:
        pass
    return fallback


def desktop_dir() -> Path:
    fallback = Path(os.environ.get("USERPROFILE") or str(Path.home())) / "Desktop"
    return _shell_folder(_CSIDL_DESKTOPDIRECTORY, fallback)


def start_menu_programs_dir() -> Path:
    appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    fallback = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
    return _shell_folder(_CSIDL_PROGRAMS, fallback)


def app_config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / APP_NAME


def make_shortcut(link: Path, target: Path, workdir: Path) -> bool:
    """通过环境变量安全传递路径给 PowerShell 创建快捷方式，避免单引号注入/失败。"""
    script = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:WB_LINK);"
        "$s.TargetPath=$env:WB_TARGET;"
        "$s.WorkingDirectory=$env:WB_WORKDIR;"
        "$s.IconLocation=$env:WB_TARGET + ',0';"
        "$s.Save()"
    )
    env = os.environ.copy()
    env["WB_LINK"] = str(link)
    env["WB_TARGET"] = str(target)
    env["WB_WORKDIR"] = str(workdir)
    try:
        link.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            env=env,
            capture_output=True,
            timeout=25,
            creationflags=_CREATE_NO_WINDOW,
        )
        return link.exists()
    except Exception:
        return False


def set_run_key(enable: bool, exe: Path) -> None:
    try:
        with winreg.CreateKeyEx(
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE
        ) as k:
            if enable:
                winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, f'"{exe}" --tray')
            else:
                try:
                    winreg.DeleteValue(k, APP_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        pass


def run_key_present() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except OSError:
        return False


def write_app_config(autostart: bool) -> None:
    folder = app_config_dir()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "config.json"
        data: dict = {}
        if path.exists():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    data = raw
            except Exception:
                data = {}
        data["autostart"] = bool(autostart)
        data.pop("first_run_done", None)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def remove_uninstall_entry() -> None:
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY)
    except OSError:
        pass


def remove_shortcuts() -> None:
    for link in (
        desktop_dir() / f"{DISPLAY_NAME}.lnk",
        start_menu_programs_dir() / f"{DISPLAY_NAME}.lnk",
        desktop_dir() / "无线外设电量.lnk",
        start_menu_programs_dir() / "无线外设电量.lnk",
    ):
        try:
            link.unlink()
        except Exception:
            pass


def run_uninstall(install_dir: Path, silent: bool = False,
                  remove_config: bool = False) -> int:
    """执行卸载：清理自启、注册表、快捷方式，并在后台延迟删除安装目录。"""
    exe = install_dir / EXE_NAME
    set_run_key(False, exe)
    remove_uninstall_entry()
    remove_shortcuts()

    cfg_dir = app_config_dir()
    if remove_config:
        shutil.rmtree(cfg_dir, ignore_errors=True)
    else:
        write_app_config(False)

    # 结束其他同名进程（跳过当前正在执行卸载的进程自身）
    my_pid = os.getpid()
    subprocess.run(
        ["taskkill", "/F", "/FI", f"PID ne {my_pid}", "/IM", EXE_NAME],
        capture_output=True,
        creationflags=_CREATE_NO_WINDOW,
    )

    # 把自删除批处理写到 %TEMP%，避免占用安装目录
    try:
        fd, cmd_path = tempfile.mkstemp(prefix="wb_uninstall_", suffix=".cmd")
        os.close(fd)
        marker = Path(cmd_path)
        marker.write_text(
            "@echo off\r\n"
            "timeout /t 2 /nobreak >nul\r\n"
            f'rmdir /s /q "{install_dir}"\r\n'
            'del /f /q "%~f0"\r\n',
            encoding="mbcs",
            errors="ignore",
        )
        subprocess.Popen(
            ["cmd", "/c", str(marker)],
            creationflags=_CREATE_NO_WINDOW,
        )
    except Exception:
        shutil.rmtree(install_dir, ignore_errors=True)

    return 0


def uninstall_gui(install_dir: Path, silent: bool = False) -> int:
    """带 Qt 确认框的卸载入口（供 WirelessBattery.exe --uninstall 与 setup.exe 共用）。"""
    from PySide6.QtWidgets import QMessageBox

    remove_config = False
    if not silent:
        answer = QMessageBox.question(
            None,
            "卸载确认",
            f"确定要卸载 {DISPLAY_NAME} 吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return 0
        cfg_answer = QMessageBox.question(
            None,
            "清理用户数据",
            "是否同时删除用户配置和已添加的外置协议？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        remove_config = cfg_answer == QMessageBox.Yes

    code = run_uninstall(install_dir, silent=silent, remove_config=remove_config)
    if not silent:
        QMessageBox.information(None, "卸载完成", f"{DISPLAY_NAME} 已卸载。")
    return code
