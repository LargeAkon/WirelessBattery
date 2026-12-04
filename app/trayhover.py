# -*- coding: utf-8 -*-
"""鼠标停在托盘图标上就弹出电量卡片。

判定方式：120ms 一次的光标坐标比对。听起来像"轮询"，但它只做两件事 ——
GetCursorPos 与一个缓存的整数矩形做包含判断，单次成本微秒级；相比早先
那套"用 UIA 跨进程问 Explorer 这个矩形是不是 ^ 按钮"的做法轻了两个数量
级，也不再有 2 秒缓存和误判。

为什么不订阅 NIN_POPUPOPEN（2026-11 实测结论）：
    Windows 的 Shell_NotifyIcon 在 NOTIFYICON_VERSION_4 下本该投递
    NIN_POPUPOPEN / NIN_POPUPCLOSE，Qt 也确实调了 NIM_SETVERSION(4)。
    但在本机的 Windows 11 上，把光标停在图标矩形正中 3 秒，给托盘消息
    窗口（QTrayIconMessageWindow）挂好 SetWindowSubclass 之后依然一条
    消息都收不到；手动补一次 NIM_SETVERSION(4) 返回成功，同样收不到。
    Win11 的托盘悬停已由 Explorer 自己接管，不再广播给图标所有者。
    所以事件那条路只留作"如果系统肯发就用"，主路径必须是坐标。

全屏时不打扰由两道判断合成（见 _should_stay_quiet）：
    1. SHQueryUserNotificationState 为 3（D3D 独占全屏）/ 4（演示模式）；
    2. 前台窗口矩形完整盖住它所在显示器的 rcMonitor —— 这才是无边框
       全屏（现在游戏和视频的主流形态）。普通最大化窗口下面还露着
       任务栏，矩形不等于 rcMonitor，因此照常弹，不会让用户以为坏了。
"""
from __future__ import annotations

import ctypes
import sys
import time

from PySide6.QtCore import QObject, QRect, QTimer, Signal
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QApplication

from trayplace import point_is_overflow_chevron, rect_is_overflow_chevron
from ui.card import tray_rect_ok

# shellapi.h 里 NOTIFYICONDATA 的回调事件码（仅当系统愿意发时才用得上）
NIN_POPUPOPEN = 0x0406
NIN_POPUPCLOSE = 0x0407
# Qt 的托盘回调消息号（WM_APP + 101）；老版本用过 WM_USER + 1，一并认着。
QT_TRAY_MSGS = (0x8000 + 101, 0x0400 + 1)
TRAY_WINDOW_TITLE = "QTrayIconMessageWindow"
SUBCLASS_ID = 1

POLL_MS = 120            # 光标位置比对周期。纯坐标判断，开销可忽略
RECT_REFRESH_MS = 1000    # 图标矩形多久重新问一次（任务栏重排/DPI 变化跟得上）
QUIET_CACHE_MS = 800      # 全屏闸结果的缓存时长，别每 120ms 都问一次系统
OPEN_MS = 120            # 光标进入后略等一拍：快速划过时不闪一下
LEAVE_MS = 260           # 离开后延迟收起，跨过图标与卡片之间的缝隙
REOPEN_MS = 450          # 刚收起这么短时间内不再自动弹出（连着点图标时防抖）

_MONITOR_DEFAULTTONEAREST = 2
# 这些窗口盖满整屏也不算"全屏应用"
_DESKTOP_CLASSES = {
    "Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd",
    "Windows.UI.Core.CoreWindow", "MultitaskingViewFrame",
}


class _RECT(ctypes.Structure):
    _fields_ = (
        ("left", ctypes.c_long), ("top", ctypes.c_long),
        ("right", ctypes.c_long), ("bottom", ctypes.c_long),
    )


class _MONITORINFO(ctypes.Structure):
    _fields_ = (
        ("cbSize", ctypes.c_ulong),
        ("rcMonitor", _RECT),
        ("rcWork", _RECT),
        ("dwFlags", ctypes.c_ulong),
    )


def _notification_state() -> int:
    """SHQueryUserNotificationState 的原始返回值；查不到返回 5（可打扰）。"""
    if sys.platform != "win32":
        return 5
    try:
        state = ctypes.c_int(5)
        hr = ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state))
        return state.value if hr == 0 else 5
    except Exception:
        return 5


def _foreground_fullscreen() -> bool:
    """前台窗口是否完整盖住它所在的显示器（无边框全屏）。"""
    if sys.platform != "win32":
        return False
    try:
        from ctypes import POINTER, wintypes

        user32 = ctypes.windll.user32
        # 句柄在 64 位下是大整数，不声明签名会被截成 32 位 int
        user32.GetForegroundWindow.restype = wintypes.HWND
        user32.GetClassNameW.argtypes = [
            wintypes.HWND, wintypes.LPWSTR, ctypes.c_int,
        ]
        user32.GetWindowRect.argtypes = [wintypes.HWND, POINTER(_RECT)]
        user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
        user32.MonitorFromWindow.restype = wintypes.HANDLE
        user32.GetMonitorInfoW.argtypes = [
            wintypes.HANDLE, POINTER(_MONITORINFO),
        ]

        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False

        buf = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, buf, 64)
        if buf.value in _DESKTOP_CLASSES:
            return False

        rect = _RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return False

        info = _MONITORINFO()
        info.cbSize = ctypes.sizeof(_MONITORINFO)
        hmon = user32.MonitorFromWindow(hwnd, _MONITOR_DEFAULTTONEAREST)
        if not hmon or not user32.GetMonitorInfoW(hmon, ctypes.byref(info)):
            return False

        m = info.rcMonitor
        return (rect.left <= m.left and rect.top <= m.top
                and rect.right >= m.right and rect.bottom >= m.bottom)
    except Exception:
        return False


def _should_stay_quiet() -> bool:
    """现在该不该忍住不弹。

    QUNS 只认 3（D3D 独占全屏）和 4（演示模式）：2（BUSY）和 6（勿扰时段）
    在日常使用里太常见，拿它们抑制悬停会让用户以为功能坏了；7（APP）在
    Win10/11 上对普通商店应用也会返回，同样不可靠。剩下的靠前台窗口矩形
    兜底 —— 它才是"无边框全屏"的准确判据。
    """
    if _notification_state() in (3, 4):
        return True
    return _foreground_fullscreen()


class _TraySubclass:
    """给 Qt 的托盘消息窗口挂一层窗口过程，截获 POPUPOPEN / POPUPCLOSE。

    Win11 实测收不到消息，留着是因为它零成本：万一某天系统又开始投递
    （或者用户换回 Win10），悬停就能比 120ms 轮询更早、更准地响应。
    """

    def __init__(self, owner: "TrayHover"):
        self.owner = owner
        self.hwnd = None
        self._comctl32 = None
        self._proc = None

    def install(self) -> bool:
        if sys.platform != "win32":
            return False
        try:
            from ctypes import WINFUNCTYPE, c_ssize_t, c_size_t, wintypes

            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            hwnd = self._find_window()
            if not hwnd:
                return False
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value != kernel32.GetCurrentProcessId():
                return False

            comctl32 = ctypes.WinDLL("comctl32")
            proc_type = WINFUNCTYPE(
                c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                wintypes.LPARAM, c_size_t, c_size_t,
            )
            comctl32.SetWindowSubclass.argtypes = [
                wintypes.HWND, proc_type, c_size_t, c_size_t,
            ]
            comctl32.SetWindowSubclass.restype = wintypes.BOOL
            comctl32.RemoveWindowSubclass.argtypes = [
                wintypes.HWND, proc_type, c_size_t,
            ]
            comctl32.RemoveWindowSubclass.restype = wintypes.BOOL
            comctl32.DefSubclassProc.argtypes = [
                wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
            ]
            comctl32.DefSubclassProc.restype = c_ssize_t

            proc = proc_type(self._on_message)
            if not comctl32.SetWindowSubclass(hwnd, proc, SUBCLASS_ID, 0):
                return False
            self.hwnd = hwnd
            self._comctl32 = comctl32
            # 回调对象必须一直活着，GC 掉就会在窗口过程里访问野指针
            self._proc = proc
            return True
        except Exception:
            return False

    @staticmethod
    def _find_window():
        """找本进程自己的托盘消息窗口。

        不能用 FindWindowW：它按标题返回 Z 序第一个匹配，机器上只要还有
        另一个 Qt 托盘程序（或没退干净的旧实例）就会被它抢走，pid 校验
        一失败就永久放弃。这里枚举全部同名窗口，只认 pid 指向自己的那个。
        """
        from ctypes import WINFUNCTYPE, wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        me = kernel32.GetCurrentProcessId()
        hit: list[int] = []
        enum_proc = WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows.argtypes = [enum_proc, wintypes.LPARAM]
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int
        user32.GetWindowTextW.argtypes = [
            wintypes.HWND, wintypes.LPWSTR, ctypes.c_int,
        ]

        def _cb(hwnd, _lp):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if buf.value == TRAY_WINDOW_TITLE:
                    pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    if pid.value == me:
                        hit.append(int(hwnd))
            return True

        user32.EnumWindows(enum_proc(_cb), 0)
        return hit[0] if hit else None

    def remove(self) -> None:
        if self.hwnd and self._comctl32 and self._proc is not None:
            try:
                self._comctl32.RemoveWindowSubclass(
                    self.hwnd, self._proc, SUBCLASS_ID,
                )
            except Exception:
                pass
        self.hwnd = None
        self._proc = None

    def _on_message(self, hwnd, msg, wparam, lparam, _uid, _ref):
        try:
            if msg in QT_TRAY_MSGS:
                code = int(lparam) & 0xFFFF
                if code == NIN_POPUPOPEN:
                    self.owner._enter()
                elif code == NIN_POPUPCLOSE:
                    self.owner._leave()
        except Exception:
            # 窗口过程里绝不能把异常抛回给系统
            pass
        return self._comctl32.DefSubclassProc(hwnd, msg, wparam, lparam)


class TrayHover(QObject):
    """托盘图标悬停 → 卡片。只做这一件事，动作都交给 card。"""

    supported_changed = Signal(bool)

    def __init__(self, tray, card, parent=None):
        super().__init__(parent)
        self.tray = tray
        self.card = card
        self._rect = QRect()
        # 矩形 → 是不是「^」箭头的判定缓存。UIA 查询不便宜，位置没变就不重问。
        self._rect_key: tuple | None = None
        self._chevron = False
        self._supported = False
        # 用户可以在设置里关掉悬停弹窗（关掉后只认点击）
        self._enabled = True
        self._muted = False
        self._hovering = False
        self._last_hide = 0.0
        self._rect_stamp = 0.0
        self._quiet_stamp = 0.0
        self._quiet_value = False
        self._hook = _TraySubclass(self)

        # 光标位置比对。只在悬停功能开着时跑，关掉就整个停掉。
        self._poll = QTimer(self)
        self._poll.setInterval(POLL_MS)
        self._poll.timeout.connect(self._tick)

        # 进入后略等一拍再弹：光标只是快速划过图标时不闪一下
        self._open = QTimer(self)
        self._open.setSingleShot(True)
        self._open.setInterval(OPEN_MS)
        self._open.timeout.connect(self._show_for_hover)

        self._leave_timer = QTimer(self)
        self._leave_timer.setSingleShot(True)
        self._leave_timer.setInterval(LEAVE_MS)
        self._leave_timer.timeout.connect(self._maybe_hide)

    # ---------------- 生命周期 ----------------
    def start(self) -> None:
        self._refresh_rect()
        self._install_hook(0)
        if self._enabled:
            self._poll.start()

    def _install_hook(self, tries: int) -> None:
        if self._hook.install():
            return
        # 托盘窗口可能比 start() 晚一步建好，重试几次
        if tries < 10:
            QTimer.singleShot(300, lambda: self._install_hook(tries + 1))

    def stop(self) -> None:
        self._poll.stop()
        self._open.stop()
        self._leave_timer.stop()
        self._hook.remove()

    @property
    def supported(self) -> bool:
        return self._supported

    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_enabled(self, on: bool) -> None:
        """设置页里的"悬停弹窗"开关。

        只影响悬停这一条路径：关掉后点托盘图标照常弹卡片。挂着的延时
        弹出一并取消、轮询也停掉（不占 CPU），避免"刚关掉又弹一下"。
        """
        self._enabled = bool(on)
        if not self._enabled:
            self._open.stop()
            self._poll.stop()
            self._hovering = False
            self._muted = False
        else:
            # 重新打开必须从干净状态开始。关掉期间点过托盘图标会留下
            # 「先别弹」，而那时轮询是停的，光标离开也清不掉这笔。
            self._muted = False
            self._hovering = False
            self._open.stop()
            # 矩形没变时不会重新问「是不是箭头」。关掉之前若误判过，
            # 不清掉的话重新打开仍然认为没有自己的图标。
            self._rect_key = None
            self._chevron = False
            self._refresh_rect()
            if not self._poll.isActive():
                self._poll.start()

    def mute(self) -> None:
        """用户主动收起卡片：光标还在图标上就别再弹出来。"""
        self._muted = True
        self._last_hide = time.monotonic()
        self._open.stop()
        self._leave_timer.stop()

    # ---------------- 光标进出 ----------------
    def _tick(self) -> None:
        """120ms 一次：只做坐标包含判断，必要时才问系统/图标矩形。"""
        if not self._enabled:
            return
        now = time.monotonic()
        if self._rect.isNull() or (now - self._rect_stamp) * 1000.0 >= RECT_REFRESH_MS:
            self._rect_stamp = now
            self._refresh_rect()
        if self._rect.isNull():
            # 矩形拿不到时不算"光标离开"，静音要留着
            if self._hovering:
                self._leave(clear_mute=False)
            return

        # 不往外扩。软件图标和「^」共用一条边，扩 1 像素就会吃进箭头。
        over = (not self._rect.isNull()) and self._rect.contains(QCursor.pos())
        if over:
            self._enter()
        elif self._hovering or self._muted:
            # 静音只该维持到光标离开图标。点托盘收起卡片时往往还没进入
            # 「正在悬停」，只看 _hovering 的话这笔永远清不掉，开关重新
            # 打开之后鼠标放上去也不再弹。
            self._leave()

    def _enter(self) -> None:
        """光标进入图标矩形（或被系统事件明确通知）。可重入，幂等。

        这里有两层状态，必须分开看，混在一起就是"偶尔悬停不弹"的根源：

        * `_muted` —— 用户点托盘把卡片收起来了。这条只能靠光标离开图标
          解除，否则 450ms 防抖一过卡片又自己冒出来，用户会觉得关不掉。
          所以它硬拦，连重试都不给。
        * `_hovering` —— 光标正压在图标上。它只是"位置状态"，不代表
          "已经弹过"。以前把 `_hovering = True` 写在两个 `return` 之前，
          于是任何一次被防抖 / 卡片已开 / 全屏挡回来的判断，都会把这个
          状态锁死：光标只要不离开，之后每次进来都在第一行就被短路，
          弹窗永远等不到。用户看到的就是"刚才还好好的，这会儿怎么不动了"，
          非得把鼠标挪开再放回去才好。
        """
        if not self._enabled or self._muted:
            return
        # 系统有时会在光标还停在「^」上时，给旁边这枚图标投递悬停。
        # 坐标不在自己的图标里就不当成进入。
        if not self._cursor_in_rect():
            return
        if self._hovering:
            # 还压在图标上：条件一旦成立就补弹，别等到光标离开再回来。
            if self._open.isActive() or not self._openable() or self._quiet():
                return
            self._open.start()
            return
        if self._cursor_on_chevron():
            return
        self._hovering = True
        if not self._openable():
            return
        if self._quiet():
            return
        self._open.start()

    def _leave(self, clear_mute: bool = True) -> None:
        """光标离开图标。解除 mute —— 它是"点完还压在图标上"的临时状态。

        clear_mute=False 用于"矩形暂时拿不到"那条路径：图标被收进「^」、
        任务栏正在重排的瞬间也会走到这，那不是光标离开，不该顺手解静音。
        """
        if clear_mute:
            self._muted = False
        self._open.stop()
        if not self._hovering:
            return
        self._hovering = False
        if (
            self.card.isVisible()
            and self._is_hover_card()
            and not self._leave_timer.isActive()
        ):
            self._leave_timer.start()

    def _quiet(self) -> bool:
        """全屏/演示状态，带缓存，别每 120ms 都走一遍系统调用。"""
        now = time.monotonic()
        if (now - self._quiet_stamp) * 1000.0 >= QUIET_CACHE_MS:
            self._quiet_stamp = now
            self._quiet_value = _should_stay_quiet()
        return self._quiet_value

    def _cursor_in_rect(self) -> bool:
        return (not self._rect.isNull()) and self._rect.contains(QCursor.pos())

    def _cursor_on_chevron(self) -> bool:
        pos = QCursor.pos()
        return point_is_overflow_chevron(pos.x(), pos.y())

    def _show_for_hover(self) -> None:
        if not self._openable():
            return
        if self._quiet():
            return
        # 等这 120ms 的时候光标可能已经挪到「^」上。不在软件图标上就不开。
        if not self._cursor_in_rect() or self._cursor_on_chevron():
            return
        self.card.show_near(self._rect, activate=False)

    # ---------------- 位置 ----------------
    def _refresh_rect(self) -> None:
        """问系统要图标矩形。拿到的一定是图标本身，不是「^」按钮。

        图标被收进「显示隐藏的图标」之后，Shell_NotifyIconGetRect 返回的
        就是那枚箭头自己的矩形（见 trayplace 的说明）。这个矩形尺寸完全
        合规，只有问 UIA 中心是什么控件才能分辨。不滤掉它，后果是两头都不对：
        悬在箭头上会莫名弹出卡片，悬在真图标上反而没反应。

        UIA 要跨进程问 Explorer，不能每秒都做 —— 只在矩形发生变化时问一次。
        位置没变，结论也不会变。
        """
        try:
            rect = self.tray.geometry()
        except Exception:
            rect = QRect()
        ok = tray_rect_ok(rect)
        if ok:
            key = (rect.x(), rect.y(), rect.width(), rect.height())
            if key != self._rect_key:
                self._rect_key = key
                self._chevron = rect_is_overflow_chevron(rect)
            if self._chevron:
                ok = False
        self._rect = QRect(rect) if ok else QRect()
        if ok != self._supported:
            self._supported = ok
            self.supported_changed.emit(ok)

    def _anchor_rect(self) -> QRect:
        """卡片锚点。图标矩形拿不到时退回光标所在屏幕的右下角。"""
        if self._rect.isNull():
            self._refresh_rect()
        if not self._rect.isNull():
            return self._rect
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        if screen is None:
            return QRect()
        geo = screen.availableGeometry()
        return QRect(geo.right() - 56, geo.bottom() - 40, 24, 24)

    # ---------------- 收起 ----------------
    def _openable(self) -> bool:
        if not self._enabled or self._muted or self.card.isVisible():
            return False
        # 右键菜单（或任何弹出层）正开着时别再冒一张卡片出来
        if QApplication.activeModalWidget() is not None:
            return False
        if QApplication.activePopupWidget() is not None:
            return False
        if self.card.hidden_recently(REOPEN_MS / 1000.0):
            return False
        return (time.monotonic() - self._last_hide) > (REOPEN_MS / 1000.0)

    def _is_hover_card(self) -> bool:
        """这张卡片是不是悬停弹出来的（点托盘图标唤出的那张不算）。"""
        return bool(getattr(self.card, "_hover_shown", False))

    def _over_card(self, pos) -> bool:
        if not self.card.isVisible():
            return False
        geo = self.card.frameGeometry()
        return geo.adjusted(-8, -8, 8, 8).contains(pos)

    def _maybe_hide(self) -> None:
        if not self.card.isVisible():
            return
        if not self._is_hover_card():
            # 点开的卡片不跟鼠标走，收起交给卡片的失焦逻辑与再点托盘
            return
        # 换肤/毛玻璃的圆形揭开还没播完：这会儿收起来，动效等于被剪掉。
        # 等下一轮再判断。
        if self.card.reveal_active():
            self._leave_timer.start()
            return
        pos = QCursor.pos()
        if self._over_card(pos) or self._rect.contains(pos):
            # 光标还在卡片或图标上，先留着。但必须接着盯：从图标挪进卡片
            # 只会产生一次"离开图标"，之后从卡片直接移到别处不会再触发
            # 任何进出事件，少了这根看门狗链，卡片就永久留在屏幕上 ——
            # 用户看到的就是"移开了也不消失，得再点一下才没"。
            self._leave_timer.start()
            return
        if QApplication.activeModalWidget() is not None:
            self._leave_timer.start()
            return
        self._last_hide = time.monotonic()
        self.card.hide_card()


__all__ = ["TrayHover"]
