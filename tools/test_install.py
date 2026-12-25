# -*- coding: utf-8 -*-
"""安装流程验证：在临时目录合成 payload.tar.xz，验证解压/快捷方式/配置/注册表写入。

快捷方式目录与注册表均隔离到临时目录或 mock，避免污染真实用户环境。
"""
from __future__ import annotations

import io
import lzma
import os
import sys
import tarfile
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "installer"))

import setup as installer  # noqa: E402


def _make_synthetic_payload(path: Path) -> None:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        data = b"dummy executable"
        info = tarfile.TarInfo(name=installer.EXE_NAME)
        info.size = len(data)
        tf.addfile(info, io.BytesIO(data))
    path.write_bytes(lzma.compress(buf.getvalue()))


class _FakeRegKey:
    def __init__(self, store: dict, path: str):
        self._store = store
        self._path = path

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def main() -> int:
    orig_appdata = os.environ.get("APPDATA")
    with tempfile.TemporaryDirectory(prefix="wb_inst_test_") as tmp:
        tmp_path = Path(tmp)
        target = tmp_path / "install"
        payload = tmp_path / "payload.tar.xz"
        fake_appdata = tmp_path / "appdata"
        fake_desktop = tmp_path / "Desktop"
        fake_programs = tmp_path / "Programs"
        for d in (fake_appdata, fake_desktop, fake_programs):
            d.mkdir(parents=True, exist_ok=True)
        os.environ["APPDATA"] = str(fake_appdata)

        _make_synthetic_payload(payload)

        reg_store: dict[tuple[str, str], object] = {}

        def fake_create_key(_root, subkey, *_args):
            return _FakeRegKey(reg_store, subkey)

        def fake_open_key(_root, subkey, *_args):
            if not any(k[0] == subkey for k in reg_store):
                raise FileNotFoundError(subkey)
            return _FakeRegKey(reg_store, subkey)

        def fake_set_value(key: _FakeRegKey, name: str, _res, _typ, value):
            reg_store[(key._path, name)] = value

        def fake_query_value(key: _FakeRegKey, name: str):
            val = reg_store.get((key._path, name))
            if val is None:
                raise FileNotFoundError(name)
            return val, 1

        def fake_delete_value(key: _FakeRegKey, name: str):
            if (key._path, name) not in reg_store:
                raise FileNotFoundError(name)
            reg_store.pop((key._path, name), None)

        def fake_delete_key(_root, subkey):
            for k in [k for k in reg_store if k[0] == subkey]:
                reg_store.pop(k, None)

        try:
            with (
                mock.patch.object(installer, "desktop_dir", return_value=fake_desktop),
                mock.patch.object(installer, "start_menu_programs_dir", return_value=fake_programs),
                mock.patch("winreg.CreateKeyEx", side_effect=fake_create_key),
                mock.patch("winreg.OpenKey", side_effect=fake_open_key),
                mock.patch("winreg.SetValueEx", side_effect=fake_set_value),
                mock.patch("winreg.QueryValueEx", side_effect=fake_query_value),
                mock.patch("winreg.DeleteValue", side_effect=fake_delete_value),
                mock.patch("winreg.DeleteKey", side_effect=fake_delete_key),
            ):
                worker = installer.InstallWorker(target, payload, True, True, True)
                worker.progress.connect(lambda _pct, _text: None)
                errors: list[str] = []
                worker.failed.connect(errors.append)
                worker.run()

                if errors:
                    print("安装失败:", errors)
                    return 1

                exe = target / installer.EXE_NAME
                desk_link = fake_desktop / f"{installer.DISPLAY_NAME}.lnk"
                menu_link = fake_programs / f"{installer.DISPLAY_NAME}.lnk"

                assert exe.exists(), "主程序未解压"
                assert not (target / "uninstall.exe").exists(), "不应再复制独立的 uninstall.exe"
                assert desk_link.exists(), "桌面快捷方式未创建"
                assert menu_link.exists(), "开始菜单快捷方式未创建"

                uninst_str = reg_store.get((installer.UNINSTALL_KEY, "UninstallString"))
                assert uninst_str == f'"{exe}" --uninstall', f"UninstallString 异常: {uninst_str}"

                cfg_path = fake_appdata / installer.APP_NAME / "config.json"
                assert cfg_path.exists(), "配置未写入"

                print("主程序存在:", exe.exists(), "| 无独立 uninstall.exe: True")
                print("桌面快捷方式:", desk_link.exists())
                print("开始菜单快捷方式:", menu_link.exists())
                print("开机自启项:", reg_store.get((installer.RUN_KEY, installer.APP_NAME)))
                print("卸载注册表:", reg_store.get((installer.UNINSTALL_KEY, "DisplayName")), "|", uninst_str)
                print("安装流程验证通过")
        finally:
            if orig_appdata is None:
                os.environ.pop("APPDATA", None)
            else:
                os.environ["APPDATA"] = orig_appdata
    print("清理完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
