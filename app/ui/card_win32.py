# -*- coding: utf-8 -*-
"""CardWindow 使用的 Win32 无边框与置顶辅助函数。"""
from __future__ import annotations

import ctypes
import sys

# 换肤会重刷顶层窗口样式。Windows 11 趁机把标题栏补回去：最小化、最大化、关闭。
_CAPTION_MASK = (
    0x00C00000  # WS_CAPTION
    | 0x00040000  # WS_THICKFRAME
    | 0x00080000  # WS_SYSMENU
    | 0x00020000  # WS_MINIMIZEBOX
    | 0x00010000  # WS_MAXIMIZEBOX
)
_WM_STYLECHANGING = 0x007C
_WM_NCCALCSIZE = 0x0083
_GWL_STYLE_WPARAM = 0xFFFFFFF0  # (DWORD)GWL_STYLE


class _STYLESTRUCT(ctypes.Structure):
    _fields_ = (("styleOld", ctypes.c_uint), ("styleNew", ctypes.c_uint))


def _windows_api():
    return ctypes.windll.user32, ctypes.windll.kernel32


def handle_frameless_native_event(eventType, message) -> tuple[bool, int] | None:
    """拦截 WM_NCCALCSIZE / WM_STYLECHANGING，阻止 Windows 补回标题栏按钮。

    返回 (handled, result)；未处理返回 None。
    """
    if sys.platform != "win32" or not message:
        return None
    try:
        name = bytes(eventType)
    except Exception:
        name = b""
    if name != b"windows_generic_MSG":
        return None
    try:
        msg = ctypes.wintypes.MSG.from_address(int(message))
        if msg.message == _WM_NCCALCSIZE and msg.wParam:
            return True, 0
        if (
            msg.message == _WM_STYLECHANGING
            and (int(msg.wParam) & 0xFFFFFFFF) == _GWL_STYLE_WPARAM
            and msg.lParam
        ):
            bits = ctypes.sizeof(ctypes.c_void_p) * 8
            addr = int(msg.lParam) & ((1 << bits) - 1)
            style = _STYLESTRUCT.from_address(addr)
            style.styleNew = (int(style.styleNew) & ~_CAPTION_MASK) & 0xFFFFFFFF
    except Exception:
        pass
    return None


def suppress_native_caption(widget) -> None:
    """摘掉已经补上的标题栏，并让 DWM 不要再画非客户区。"""
    if sys.platform != "win32":
        return
    try:
        hwnd = int(widget.winId())
    except Exception:
        return
    if not hwnd:
        return
    try:
        user32 = ctypes.windll.user32
        if ctypes.sizeof(ctypes.c_void_p) == 8:
            get_long = user32.GetWindowLongPtrW
            set_long = user32.SetWindowLongPtrW
            get_long.restype = ctypes.c_ssize_t
            set_long.restype = ctypes.c_ssize_t
            long_type = ctypes.c_ssize_t
        else:
            get_long = user32.GetWindowLongW
            set_long = user32.SetWindowLongW
            get_long.restype = ctypes.c_long
            set_long.restype = ctypes.c_long
            long_type = ctypes.c_long
        get_long.argtypes = [ctypes.c_void_p, ctypes.c_int]
        set_long.argtypes = [ctypes.c_void_p, ctypes.c_int, long_type]
        style = int(get_long(hwnd, -16)) & 0xFFFFFFFF
        cleared = style & ~_CAPTION_MASK
        if cleared != style:
            set_long(hwnd, -16, cleared)
            user32.SetWindowPos.argtypes = [
                ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                ctypes.c_uint,
            ]
            user32.SetWindowPos.restype = ctypes.c_int
            user32.SetWindowPos(
                hwnd, 0, 0, 0, 0, 0,
                0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020,
            )
        policy = ctypes.c_int(1)  # DWMNCRP_DISABLED
        dwmapi = ctypes.windll.dwmapi
        dwmapi.DwmSetWindowAttribute.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint,
        ]
        dwmapi.DwmSetWindowAttribute.restype = ctypes.c_long
        dwmapi.DwmSetWindowAttribute(
            hwnd, 2, ctypes.byref(policy), ctypes.sizeof(policy),
        )
    except Exception:
        pass


def force_foreground(widget) -> None:
    """借前台线程输入队列把卡片提到前台（仅点击托盘时调用）。"""
    if sys.platform != "win32":
        return
    try:
        user32, kernel32 = _windows_api()
        hwnd = int(widget.winId())
        fg = int(user32.GetForegroundWindow())
        if fg == hwnd:
            return
        tid_fg = int(user32.GetWindowThreadProcessId(fg, None)) if fg else 0
        tid_me = int(kernel32.GetCurrentThreadId())
        attached = False
        if tid_fg and tid_fg != tid_me:
            attached = bool(user32.AttachThreadInput(tid_me, tid_fg, True))
        try:
            user32.BringWindowToTop(hwnd)
            user32.SetForegroundWindow(hwnd)
            user32.SetFocus(hwnd)
        finally:
            if attached:
                user32.AttachThreadInput(tid_me, tid_fg, False)
    except Exception:
        pass


def foreground_is_hwnd(widget) -> bool:
    """原生前台窗口是不是指定控件。"""
    if sys.platform != "win32":
        return False
    try:
        user32, _kernel32 = _windows_api()
        fg = int(user32.GetForegroundWindow())
    except Exception:
        return False
    if not fg:
        return False
    try:
        return fg == int(widget.winId())
    except Exception:
        return False
