# -*- coding: utf-8 -*-
"""程序入口：托盘常驻 + 定时扫描 + 插拔/唤醒联动。"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import gc
import os
import re
import sys
import threading
import zlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from PySide6.QtCore import (                                                  # noqa: E402
    QAbstractNativeEventFilter, QRect, QTime, QTimer, Qt, QThread, Signal,
)
from PySide6.QtGui import QAction, QCursor, QFont, QIcon                       # noqa: E402
from PySide6.QtWidgets import (                                               # noqa: E402
    QApplication, QMenu, QSystemTrayIcon,
)

import applog                                                                 # noqa: E402
import theme                                                                  # noqa: E402
import trayplace                                                              # noqa: E402
from config import (                                                          # noqa: E402
    APP_NAME, Config, apply_autostart_preference, autostart_enabled, set_autostart,
)
from model import Device                                                      # noqa: E402
from scanner import Scanner                                                   # noqa: E402
from trayhover import TrayHover                                               # noqa: E402
from trayplace import promote_own_tray_icon, rect_is_overflow_chevron         # noqa: E402
from ui import icons                                                          # noqa: E402
from ui.card import CardWindow, tray_rect_ok                                  # noqa: E402
from ui.diag import AutoDiagWorker, DiagWindow                                # noqa: E402

# 充电时的自动刷新间隔：用户设的 10/15/20 分钟是给"不充电、省电"用的，
# 充电中电量涨得快，还按原来的节奏卡片会明显落后于厂商驱动（插着电也不怕耗电）。
# 30 秒：充电时大约 1 分钟涨 1%，半分钟一读基本做到"驱动显示多少这里就是多少"。
# 注意 providers/evision.py 的 COOLDOWN 必须严格小于它，否则会被判成"仍在冷却"
# 而复用旧值 —— 那正是 1.5.11 之前读数滞后的原因。
CHARGE_REFRESH_MS = 30_000
# WOB/Rainy75 因打字让位后的指数退避重试间隔（毫秒），避免每 15 秒反复打断输入
_WOB_RETRY_DELAYS = (30_000, 60_000, 120_000)

# Windows 系统事件：USB 设备变更 / 休眠唤醒 / 系统主题变更
_WM_SETTINGCHANGE = 0x001A
_WM_POWERBROADCAST = 0x0218
_WM_DEVICECHANGE = 0x0219
_DBT_DEVNODES_CHANGED = 0x0007
_DBT_DEVICEARRIVAL = 0x8000
_DBT_DEVICEREMOVECOMPLETE = 0x8004
_PBT_APMRESUMESUSPEND = 0x0007
_PBT_APMRESUMEAUTOMATIC = 0x0012


class _WIN_MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt", wintypes.POINT),
    ]


class _SystemEventFilter(QAbstractNativeEventFilter):
    """监听 USB 热插拔、系统休眠唤醒与系统主题变更，防抖后触发联动。"""

    def __init__(self, on_usb, on_resume, on_theme=None):
        super().__init__()
        self._on_usb = on_usb
        self._on_resume = on_resume
        self._on_theme = on_theme

    def nativeEventFilter(self, eventType, message):
        if sys.platform != "win32":
            return False, 0
        try:
            et = bytes(eventType)
            if et not in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
                return False, 0
            msg = ctypes.cast(int(message), ctypes.POINTER(_WIN_MSG)).contents
            if msg.message == _WM_DEVICECHANGE and msg.wParam in (
                _DBT_DEVNODES_CHANGED, _DBT_DEVICEARRIVAL, _DBT_DEVICEREMOVECOMPLETE,
            ):
                self._on_usb()
            elif msg.message == _WM_POWERBROADCAST and msg.wParam in (
                _PBT_APMRESUMESUSPEND, _PBT_APMRESUMEAUTOMATIC,
            ):
                self._on_resume()
            elif msg.message == _WM_SETTINGCHANGE and self._on_theme is not None:
                self._on_theme()
        except Exception:
            pass
        return False, 0


class ScanWorker(QThread):
    """全程只留这一条扫描线程，刷新时重新启动，不再每次新建。"""

    done = Signal(list, list, str)

    def __init__(self, config: Config, parent=None):
        super().__init__(parent)
        self.config = config
        self.with_debug = False
        self.force = False
        self._stop = threading.Event()

    def stop(self) -> None:
        self._stop.set()
        try:
            from providers import evision
            evision.request_stop()
        except Exception:
            pass

    def run(self) -> None:
        self._stop.clear()
        try:
            from providers import evision
            evision.clear_stop()
            scanner = Scanner(self.config)
            devices, debug = scanner.scan(
                with_debug=self.with_debug, force=self.force, stop=self._stop,
            )
            self.done.emit(devices, debug, "")
        except Exception as exc:  # 兜底，避免线程异常吞掉界面更新
            applog.get_logger("scan").warning("扫描线程异常: %s", exc)
            self.done.emit([], [], f"{type(exc).__name__}: {exc}")
        finally:
            # 这一轮的设备表、枚举结果在本线程上就地收回。
            # 放到界面线程会把消息循环停住。
            gc.collect()


class TrayApp:
    def __init__(self, app: QApplication):
        self.app = app
        self.config = Config()
        self.devices: list[Device] = []
        self.debug_lines: list[str] = []
        self._worker: ScanWorker | None = None
        # 逻辑上的"这一轮扫描还在跑"。跟 _worker 分开记：线程对象要活到
        # finished 才算完（运行中被回收 Qt 会 abort），而按钮/定时器要的
        # 是「结果到了没有」，两者差一拍。
        self._scanning = False
        self._diag: DiagWindow | None = None
        # 充电动画：预渲染的几帧图标 + 轮换定时器
        self._tray_frames: list[QIcon] = []
        self._tray_frame = 0
        self._tray_key: tuple | None = None

        # 配色先落地。不给 QApplication 套样式表：卡片是无边框透明窗口，
        # 全局样式一换就会把后来加进来的设备行收成带标题栏的窗口。
        theme.set_mode(str(self.config.get("theme") or "dark"))
        theme.set_tray_mode(str(self.config.get("tray_theme") or "auto"))
        app_font = QFont(theme.FONT)
        app_font.setPixelSize(12)
        app.setFont(app_font)

        # 自启以配置为准，启动时纠正注册表（安装时未勾选就该是关闭）
        real = apply_autostart_preference(bool(self.config.get("autostart")))
        if bool(self.config.get("autostart")) != real:
            self.config.set("autostart", real)

        self.tray = QSystemTrayIcon(self._tray_icon(None))
        self.tray.setToolTip("外设电量 · 正在读取…")
        self.menu = self._build_menu()
        self.menu.setStyleSheet(theme.menu_qss())
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()
        # Windows 11 默认把新图标收进「^」。改注册表后要重新挂一次图标，
        # 资源管理器才会把它摆回任务栏。只对安装后的 WirelessBattery.exe 生效。
        if promote_own_tray_icon():
            self.tray.hide()
            self.tray.show()

        self.card = CardWindow(self.config)
        self.card.refresh_requested.connect(lambda: self.refresh(manual=True))
        # 空态那颗「自动查找设备」：走完整查找，不是刷新
        self.card.scan_new_requested.connect(self._lookup_all)
        self.card.interval_changed.connect(self._on_interval_changed)
        self.card.autostart_changed.connect(self._on_autostart_changed)
        self.card.theme_changed.connect(self._on_theme_changed)
        self.card.tray_theme_changed.connect(self._on_tray_theme_changed)
        self.card.hover_changed.connect(self._on_hover_changed)
        self.card.device_edited.connect(self._on_device_edited)
        self.card.diag_requested.connect(self.open_diag)
        self.card.sync_from_config()

        self.tray_pulse = QTimer()
        self.tray_pulse.setInterval(360)   # 每帧 360ms，从空充满大约 4 秒
        self.tray_pulse.timeout.connect(self._next_tray_frame)

        # 悬停托盘图标直接弹卡片（原生 tooltip 只有一行字，信息太少）
        self.hover = TrayHover(self.tray, self.card)
        self.hover.supported_changed.connect(self._on_hover_support)
        self.hover.set_enabled(bool(self.config.get("hover")))
        self.hover.start()

        self._worker = ScanWorker(self.config)
        self._worker.done.connect(self._on_scan_done)
        self._worker.finished.connect(self._on_worker_finished)
        self._wob_retry_armed = False
        self._wob_retry_step = 0
        # 完整查找（见 _lookup_all）用另一条线程：它跑的是完整诊断，
        # 耗时比普通扫描长，不能借 _worker，否则会和定时刷新抢同一个对象。
        self._lookup: AutoDiagWorker | None = None

        self.timer = QTimer()
        self.timer.setInterval(self.config.interval_ms)
        self.timer.timeout.connect(lambda: self.refresh())
        self.timer.start()

        # USB 插拔 / 休眠唤醒防抖刷新定时器
        self._event_refresh_timer = QTimer()
        self._event_refresh_timer.setSingleShot(True)
        self._event_refresh_timer.timeout.connect(lambda: self.refresh(manual=False))
        # 系统主题切换防抖定时器（tray_theme == "auto" 时刷新托盘图标）
        self._theme_timer = QTimer()
        self._theme_timer.setSingleShot(True)
        self._theme_timer.setInterval(500)
        self._theme_timer.timeout.connect(self._on_system_theme_changed)
        self._win_filter = _SystemEventFilter(
            on_usb=lambda: self._schedule_event_refresh(2500),
            on_resume=lambda: self._schedule_event_refresh(4000),
            on_theme=lambda: self._theme_timer.start(),
        )
        self.app.installNativeEventFilter(self._win_filter)

        # Rainy75 读到电量后从这一次重新计时，到点再问。
        # 和上面的全局定时器分开：让路读到的时刻不一定卡在全局那一拍上。
        self._slow_timer = QTimer()
        self._slow_timer.setSingleShot(True)
        self._slow_timer.timeout.connect(self._slow_refresh_fire)

        # 首次启动（含每次安装后的第一次）走完整查找，不走普通扫描。
        # 普通扫描只跑读取通道，读不到就只剩一句"未检测到无线外设"——
        # 用户装完看不到东西，第一反应就是卸载。完整查找会枚举端点、
        # 补设备类型，并把"有接收器但读不到"的原因算出来，还能给下一步。
        if not bool(self.config.get("first_run_done")):
            QTimer.singleShot(200, self._lookup_all)
        else:
            # 之后的启动走静默扫描：没点过按钮，就不该出现"完成对勾"。
            # 不传 force：各通道缓存都是空的，本来就会真去读；
            # 而 force 会让 Evision 直接走慢协议窗口，普通键盘白等十几秒。
            QTimer.singleShot(250, lambda: self.refresh())

    # ---------------- 菜单 ----------------
    def _build_menu(self) -> QMenu:
        menu = QMenu()
        act_refresh = QAction("立即刷新", menu)
        act_refresh.triggered.connect(lambda: self.refresh(manual=True))
        menu.addAction(act_refresh)

        act_settings = QAction("打开设置", menu)
        act_settings.triggered.connect(self._open_settings)
        menu.addAction(act_settings)

        menu.addSeparator()

        self.act_autostart = QAction("开机自启动", menu)
        self.act_autostart.setCheckable(True)
        self.act_autostart.setChecked(autostart_enabled())
        self.act_autostart.triggered.connect(self._on_menu_autostart)
        menu.addAction(self.act_autostart)

        act_diag = QAction("设备诊断", menu)
        act_diag.triggered.connect(self.open_diag)
        menu.addAction(act_diag)

        menu.addSeparator()
        act_quit = QAction("退出", menu)
        act_quit.triggered.connect(self.quit)
        menu.addAction(act_quit)
        return menu

    def _open_settings(self) -> None:
        # 先切页面、再展开：顺序反了的话入场动画是按列表页高度算的位置，
        # 设置页更高，窗口就会往下掉一截（第一次从菜单打开设置时的那个下移）
        if not self.card._settings_open:
            self.card.toggle_settings()
        self.show_card()

    def _on_tray_activated(self, reason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            if self.card.isVisible():
                self.hover.mute()
                self.card.hide_card()
                return
            # 失焦自动隐藏与再次点击可能同帧发生，做一次去抖
            if self.card.hidden_recently(0.35):
                return
            self.show_card()

    def show_card(self) -> None:
        rect = self.tray.geometry()
        if not tray_rect_ok(rect) or rect_is_overflow_chevron(rect):
            # 图标被收进「^」、任务栏自动隐藏，或矩形其实是「^」按钮时，
            # 不能拿它当锚点。退到光标所在屏幕的右下角。多显示器下用
            # primaryScreen 会弹到另一块屏；拿整条任务栏当锚点则会跑到屏幕中间。
            screen = self.app.screenAt(QCursor.pos()) or self.app.primaryScreen()
            geo = screen.availableGeometry()
            rect = QRect(geo.right() - 56, geo.bottom() - 40, 24, 24)
        self.card.show_near(rect)

    # ---------------- 图标与提示 ----------------
    @staticmethod
    def _tray_device(devices: list[Device] | None) -> Device | None:
        """托盘图标代表哪台设备：电量最低的那台。

        多台设备共用一个托盘格，塞不下每台一个格子（16px 里切格必然糊成一团），
        所以只报最该看的那台 —— 电量最低的就是最需要充电的。每台的明细
        在卡片和悬浮提示里都有。
        """
        known = [d for d in (devices or []) if d.fill_level() is not None]
        if known:
            return min(known, key=lambda d: d.fill_level())
        return (devices or [None])[0]

    def _tray_icon(self, devices: list[Device] | None) -> QIcon:
        ink = theme.tray_icon_color()
        dev = self._tray_device(devices)
        if dev is None:
            return icons.tray_icon(None, ink)
        return icons.tray_icon(dev.fill_level(), ink)

    def _update_tray_icon(self) -> None:
        """按当前设备与托盘配色模式刷新托盘图标；正在充电就切成绿色流动动画。"""
        dev = self._tray_device(self.devices)
        ink = theme.tray_icon_color()
        charge_ink = theme.tray_charge_color()
        key = (
            ink,
            charge_ink,
            None if dev is None else (dev.fill_level(), dev.grade, bool(dev.charging)),
        )
        if key == self._tray_key:
            return
        self._tray_key = key

        self.tray_pulse.stop()
        self._tray_frames = []
        self._tray_frame = 0

        if dev is not None and dev.charging:
            self._tray_frames = icons.tray_charge_frames(ink, charge_ink, dev.fill_level())
            self.tray.setIcon(self._tray_frames[0])
            self.tray_pulse.start()
        else:
            self.tray.setIcon(self._tray_icon(self.devices))

    def _next_tray_frame(self) -> None:
        if not self._tray_frames:
            self.tray_pulse.stop()
            return
        self._tray_frame = (self._tray_frame + 1) % len(self._tray_frames)
        self.tray.setIcon(self._tray_frames[self._tray_frame])

    def _tooltip(self) -> str:
        if not self.devices:
            return "未检测到无线外设"
        lines = []
        for dev in self.devices:
            if dev.grade:
                lines.append(f"{dev.name}  {dev.grade}")
            elif dev.level is None:
                note = ("不提供电量"
                        if (dev.raw or {}).get("state") == "无电量接口" else "未读到")
                lines.append(f"{dev.name}  --  {note}")
            else:
                mark = " · 充电中" if dev.charging else ""
                lines.append(f"{dev.name}  {dev.percent_text}%{mark}")
        return "\n".join(lines)

    def _on_hover_support(self, _ok: bool) -> None:
        # 悬停可用与否只影响"要不要显示原生文字提示"，见 _sync_tooltip
        self._sync_tooltip()

    def _on_hover_changed(self, checked: bool) -> None:
        self.hover.set_enabled(bool(checked))
        self._sync_tooltip()

    def _sync_tooltip(self) -> None:
        """能靠悬停弹卡片时就把原生那一行提示清掉。

        两套提示同时出现会"文字卡片一闪一闪"，而且原生 tooltip 长得跟
        卡片完全不搭。图标被折进「^」里、或用户在设置里关掉了悬停弹窗
        时，再退回文字提示 —— 否则鼠标停在图标上就什么也看不到了。
        """
        text = "" if (self.hover.supported and self.hover.enabled) else self._tooltip()
        if self.tray.toolTip() != text:
            self.tray.setToolTip(text)

    # ---------------- 完整查找设备 ----------------
    def _lookup_all(self, tries: int = 0) -> None:
        """完整跑一遍：枚举端点、按接收器分组、补类型、算清读不到的原因。

        两个入口共用这一套 —— 首次启动（first_run_done 为假时自动跑一次），
        以及卡片空态里的「自动查找设备」。它和 refresh() 的边界很硬：

        * refresh() 只跑已知协议的通道，陌生接收器对它是隐形的 ——
          通道 enumerate 后匹配不上就丢弃，连"有这么个东西"都不知道。
        * 只有这里会 describe_endpoints() 全量枚举 HID，把"有接收器
          但读不到"的接收器列出来并给出原因。

        结果直接落卡片和托盘，不弹诊断窗口 —— 普通用户不该先认识
        "端点""厂商页"这些词，他只需要知道有没有找到、没找到该点哪里。
        """
        if (self._scanning or self._worker.isRunning()
                or (self._lookup is not None and self._lookup.isRunning())):
            # 上一轮还在读：让开一拍再来，别让两条线程同时占 hidapi。
            # 等太久就不再补了 —— 用户随时可以再点一次。
            if tries < 8:
                QTimer.singleShot(400, lambda: self._lookup_all(tries + 1))
            return
        self._scanning = True
        self.tray.setToolTip("正在查找附近的外设…")
        self.card.set_loading(True, "正在查找附近的外设…")
        # 查找要跑十几秒（WOB 键盘一轮慢探测就 14 秒），先把卡片亮出来，
        # 让用户看见"正在做事情"，而不是对着一个没反应的图标等。
        self.show_card()
        self._lookup = AutoDiagWorker(self.config, "diag")
        self._lookup.done.connect(self._on_lookup_done)
        self._lookup.finished.connect(self._on_lookup_finished)
        self._lookup.start()

    def _on_lookup_finished(self) -> None:
        # 与 _on_worker_finished 同理：done 万一没送到，别让 _scanning 卡死
        self._scanning = False
        # 线程对象要活到 finished 之后才算真的退出。在信号里立刻丢掉引用，
        # 析构可能撞上线程收尾（Qt 会 abort），下一次事件循环再放掉。
        QTimer.singleShot(0, self._drop_lookup_worker)

    def _drop_lookup_worker(self) -> None:
        self._lookup = None

    def _on_lookup_done(self, result: dict) -> None:
        self.config.set("first_run_done", True)
        devices = list(result.get("devices") or [])
        failed = list(result.get("failed") or [])
        self.debug_lines = list(result.get("logs") or [])
        self.devices = devices

        self.card.set_loading(False)
        self.card.set_last_refresh(QTime.currentTime().toString("HH:mm"))
        if devices:
            self.card.set_devices(devices)
        elif failed:
            # 接收器在、但内置协议没对上：这是最容易"看起来坏了"的一档。
            # 重跑查找只会得到同样的结果，所以按钮直接指向诊断页的添加设备。
            self.card.set_devices([], error=(
                f"找到 {len(failed)} 只接收器，但读不到电量\n"
                "去「添加设备」里指定型号试读一次"), action="diag")
        else:
            # 端点一个都没枚举到：接收器可能没插、没上电，或者根本不是 HID。
            self.card.set_devices([], error=(
                "没有检测到无线外设\n"
                "确认接收器插好、设备已开机，再点「自动查找设备」"),
                action="lookup")

        self._update_tray_icon()
        self._sync_tooltip()
        self._sync_timer_interval()
        if self._diag:
            self._diag.update_devices(devices, self.debug_lines)

        if devices:
            self.tray.showMessage(
                APP_NAME, f"已找到 {len(devices)} 台设备",
                QSystemTrayIcon.Information, 4000)
        elif failed:
            self.tray.showMessage(
                "找到接收器，但读不到电量",
                "打开设备诊断 → 添加设备，选型号试读一次即可",
                QSystemTrayIcon.Information, 8000)
        else:
            self.tray.showMessage(
                "没有找到无线外设",
                "确认接收器插好、设备已开机。之后可右键托盘图标 → 设备诊断手动查找。",
                QSystemTrayIcon.Information, 8000)

        # 卡片在开始查找时已经亮出来了，这里只更新内容。
        # 别再 show 一次：用户中途把卡片关掉，不该被结果又弹回来。

    # ---------------- 刷新 ----------------
    def refresh(self, manual: bool = False, force: bool | None = None) -> None:
        if self._scanning or self._worker.isRunning():
            return
        if force is None:
            force = manual
        if manual:
            self.card.set_loading(True)
        self._worker.with_debug = False
        self._worker.force = force
        self._scanning = True
        self._worker.start()

    def _on_worker_finished(self) -> None:
        # 线程都退完了，这一轮一定结束了。万一 done 没送到（异常路径），
        # 这里兜住：否则 _scanning 永远是 True，之后再也刷不动。
        self._scanning = False

    def _on_scan_done(self, devices: list, debug: list, error: str) -> None:
        self._scanning = False
        self.devices = devices
        if debug:
            self.debug_lines = debug
        self.card.set_loading(False)
        self.card.set_last_refresh(QTime.currentTime().toString("HH:mm"))
        self.card.set_devices(self.devices, error or None)
        self._update_tray_icon()
        self._sync_tooltip()
        self._sync_timer_interval()
        if self._diag:
            self._diag.update_devices(self.devices, self.debug_lines)
        self._schedule_wob_retry()
        self._schedule_slow_refresh()

    def _schedule_event_refresh(self, delay_ms: int) -> None:
        """USB 插拔或系统唤醒后延迟触发一次刷新；连续事件自动防抖合并。"""
        if not self._event_refresh_timer.isActive() or self._event_refresh_timer.remainingTime() < delay_ms:
            self._event_refresh_timer.start(delay_ms)

    def _schedule_slow_refresh(self) -> None:
        """慢协议读到之后，按设置间隔再问一次。让路期间由退避重试接手。"""
        from providers import evision
        self._slow_timer.stop()
        if evision.wob_waiting():
            return
        delay = evision.seconds_until_slow_refresh()
        if delay is None:
            return
        # 下限 5 秒，杜绝异常边界下退化成 1ms 死循环轰炸接收器
        self._slow_timer.start(max(5_000, int(delay * 1000)))

    def _slow_refresh_fire(self) -> None:
        if self._scanning or self._worker.isRunning():
            self._slow_timer.start(15_000)
            return
        self.refresh()

    def _schedule_wob_retry(self) -> None:
        """到点该问、键盘却按着：按退避间隔（30s → 60s → 120s）再试。

        避免在用户连续打字或游戏时每 15 秒就往接收器插一次帧。
        读到之后重置退避并按设置间隔重新计时。
        """
        from providers import evision
        if not evision.wob_waiting():
            self._wob_retry_armed = False
            self._wob_retry_step = 0
            return
        if self._wob_retry_armed:
            return
        self._wob_retry_armed = True
        idx = min(self._wob_retry_step, len(_WOB_RETRY_DELAYS) - 1)
        delay_ms = _WOB_RETRY_DELAYS[idx]
        self._wob_retry_step += 1
        QTimer.singleShot(delay_ms, self._wob_retry_fire)

    def _wob_retry_fire(self) -> None:
        self._wob_retry_armed = False
        if self._scanning or self._worker.isRunning():
            self._wob_retry_armed = True
            QTimer.singleShot(30_000, self._wob_retry_fire)
            return
        self.refresh()

    def _sync_timer_interval(self) -> None:
        """按"是否在充电"决定下一次自动刷新的间隔。"""
        charging = any(bool(d.charging) for d in self.devices)
        ms = CHARGE_REFRESH_MS if charging else self.config.interval_ms
        if self.timer.interval() != ms:
            self.timer.setInterval(ms)

    # ---------------- 设置联动 ----------------
    def _on_interval_changed(self, _minutes: int) -> None:
        # 间隔已经写进 config，这里只按"是否充电"重算定时器。
        # Rainy75 的下一次读取也改用新间隔，从上次读到的时刻算。
        from providers import evision
        evision.set_refresh_interval(self.config.interval_minutes * 60)
        self._sync_timer_interval()
        self._schedule_slow_refresh()

    def _on_menu_autostart(self, checked: bool) -> None:
        self._on_autostart_changed(bool(checked))

    def _on_autostart_changed(self, checked: bool) -> None:
        self.config.set("autostart", bool(checked))
        set_autostart(bool(checked))
        real = autostart_enabled()
        self.config.set("autostart", real)
        self.act_autostart.blockSignals(True)
        self.act_autostart.setChecked(real)
        self.act_autostart.blockSignals(False)
        self.card.sync_from_config()
        if checked and not real:
            self.tray.showMessage(
                "开机自启设置失败",
                "无法写入注册表启动项，请检查安全软件拦截。",
                QSystemTrayIcon.Warning, 5000,
            )

    def _on_tray_theme_changed(self, mode: str) -> None:
        theme.set_tray_mode(mode)
        self._update_tray_icon()

    def _on_system_theme_changed(self) -> None:
        if theme.current_tray_mode() == "auto":
            self._update_tray_icon()

    def _on_device_edited(self) -> None:
        """用户编辑或恢复默认设备名称/类型后，立即刷新界面并触发重扫。"""
        self.refresh(manual=True)

    def _on_theme_changed(self, mode: str) -> None:
        theme.set_mode(mode)
        # 不能再 app.setStyleSheet。Qt 会把整棵控件树重刷一遍，藏在列表页里的
        # 设备行会被收成带最小化、最大化、关闭的窗口，落在屏幕左上角和正中。
        # 没检测到设备时没有这些行，所以只有这种情况才会出现。
        # 菜单自己换样式；卡片只换设置页，不碰设备行。
        self.menu.setStyleSheet(theme.menu_qss())
        self.card.apply_theme()
        # 托盘图标配色已固定（不随深浅主题变化），这里不用重建图标。
        # 诊断页关过之后对象还在。这里仍然通知它换肤，但由它自己保证
        # 关着的窗口不会被重新显示。
        if self._diag:
            self._diag.apply_theme()

    # ---------------- 诊断 ----------------
    def open_diag(self) -> None:
        if self._diag is None:
            self._diag = DiagWindow(self.config)
            self._diag.rule_changed.connect(lambda: self.refresh(manual=True))
        self._diag.update_devices(self.devices, self.debug_lines)
        self._diag.show()
        self._diag.raise_()
        self._diag.activateWindow()

    def quit(self) -> None:
        self.timer.stop()
        self._slow_timer.stop()
        self._event_refresh_timer.stop()
        self._theme_timer.stop()
        self.app.removeNativeEventFilter(self._win_filter)
        self.hover.stop()
        self.tray_pulse.stop()
        # 先发起协作式停止，再短等线程自然收尾
        for thread in (self._worker, self._lookup):
            if thread is not None and thread.isRunning() and hasattr(thread, "stop"):
                thread.stop()
        for thread in (self._worker, self._lookup):
            if thread is not None and thread.isRunning():
                thread.wait(1500)
                if thread.isRunning():
                    trayplace.cleanup_uia()
                    self.tray.hide()
                    os._exit(0)
        trayplace.cleanup_uia()
        self.tray.hide()
        self.app.quit()


def _instance_pipe_name() -> str:
    """按当前用户隔离单实例命名管道，避免多用户环境冲突（不引入 hashlib）。"""
    raw_user = os.environ.get("USERNAME") or os.environ.get("USER") or "default"
    safe = re.sub(r"[^A-Za-z0-9_-]", "", raw_user)
    suffix = f"{zlib.crc32(raw_user.encode('utf-8', 'ignore')) & 0xFFFFFFFF:08x}"
    return f"{APP_NAME}_{safe}_{suffix}" if safe else f"{APP_NAME}_{suffix}"


def acquire_single_instance(on_wakeup=None) -> bool:
    from PySide6.QtNetwork import QLocalServer, QLocalSocket

    pipe_name = _instance_pipe_name()
    socket = QLocalSocket()
    socket.connectToServer(pipe_name)
    if socket.waitForConnected(250):
        socket.write(b"show\n")
        socket.flush()
        socket.waitForBytesWritten(200)
        socket.disconnectFromServer()
        return False
    QLocalServer.removeServer(pipe_name)
    server = QLocalServer()
    if on_wakeup is not None:
        def _handle_conn():
            while server.hasPendingConnections():
                conn = server.nextPendingConnection()
                if conn is None:
                    continue
                conn.readyRead.connect(conn.readAll)
                conn.disconnected.connect(conn.deleteLater)
                conn.disconnectFromServer()
            on_wakeup()
        server.newConnection.connect(_handle_conn)
    if not server.listen(pipe_name):
        applog.get_logger("main").warning("单实例管道监听失败: %s", server.errorString())
    globals()["_instance_server"] = server  # 保活
    return True


def main() -> int:
    applog.setup()
    QApplication.setAttribute(Qt.AA_DontCreateNativeWidgetSiblings, True)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    if "--uninstall" in sys.argv:
        from uninstall_helper import uninstall_gui

        install_dir = Path(sys.executable).resolve().parent
        return uninstall_gui(install_dir, silent="--silent" in sys.argv)

    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(icons.app_icon(64)))

    holder: list[TrayApp] = []

    def _wakeup() -> None:
        if holder:
            holder[0].show_card()

    if not acquire_single_instance(on_wakeup=_wakeup):
        return 0

    tray_app = TrayApp(app)
    holder.append(tray_app)
    globals()["_tray_app"] = tray_app
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
