# -*- coding: utf-8 -*-
"""系统空闲时间：发厂商命令帧之前确认用户没在打字。

2.4G 键盘的厂商命令与按键报文共用同一条空中链路（多数接收器连 HID 接口
都是同一个，只在 collection 上分家）。按键中途插一帧，key-up 会被挤到
命令往返之后 —— 用户看到的就是"按 w 半天没反应，过一会一串字冒出来"。

所以这里的规矩是**让位优先**：
    用户正在连续输入时，这一轮干脆不发帧，等下次刷新再说。

原来这里是"最多等 1.2 秒就硬发"，等于用户打字打到一半也会被插帧，
是按键延迟的直接来源之一。现在改成等不到空隙就返回 False，由调用方
放弃本轮（不记失败、不动缓存）。
"""
from __future__ import annotations

import ctypes
import time
from ctypes import wintypes

# 需要多长的输入空隙才允许插一帧。0.6 秒足够覆盖正常打字的字间停顿，
# 又短到不会让"刚停手"的用户多等。
IDLE_NEED = 0.6
# 最多为一帧等多久。超时即放弃本轮，不做"等不及就硬发"。
IDLE_LIMIT = 3.0


class _LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def idle_seconds() -> float | None:
    info = _LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(_LASTINPUTINFO)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        return None
    # GetTickCount 32 位，49 天回绕，所以取 GetTickCount64 的低 32 位对齐
    tick = ctypes.windll.kernel32.GetTickCount64() & 0xFFFFFFFF
    return max(0.0, ((tick - info.dwTime) & 0xFFFFFFFF) / 1000.0)


def wait_idle(need: float = IDLE_NEED, limit: float = IDLE_LIMIT) -> bool:
    """等到空闲 >= need 秒。返回 True 表示可以发帧，False 表示用户一直在输入。

    判定不了空闲（拿不到 GetLastInputInfo）时按"可以发"处理：
    这种情况极罕见，而且数据比体感更重要。
    """
    return _wait_gap(idle_seconds, need, limit)


def _wait_gap(reader, need: float, limit: float) -> bool:
    deadline = time.monotonic() + limit
    while True:
        gap = reader()
        if gap is None or gap >= need:
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.03)


def keyboard_down() -> bool:
    """当前有没有键盘键按着。鼠标键不算。

    GetLastInputInfo 把鼠标也算进"正在输入"。Rainy75 的真电量要连续问大约
    10 秒才到，鼠标一动就停的话，人坐在电脑前永远等不到那一包。挤掉 key-up
    的是键盘报文，所以慢查询只看键盘。
    """
    try:
        get = ctypes.windll.user32.GetAsyncKeyState
    except Exception:
        return False
    # 0x01–0x06 是鼠标键，从退格开始才是键盘。
    for vk in range(0x08, 0xFF):
        if get(vk) & 0x8000:
            return True
    return False


def clear_keyboard_edges() -> None:
    """清掉 GetAsyncKeyState 的历史按下边沿位（bit 0）。

    在进入慢等待窗口前调用一次，之后再调用 keyboard_activity() 就能
    捕获两次轮询间隙里发生过的短按，避免快打字漏检。
    """
    try:
        get = ctypes.windll.user32.GetAsyncKeyState
    except Exception:
        return
    for vk in range(0x08, 0xFF):
        get(vk)


def keyboard_activity() -> bool:
    """当前有键按着，或自上次检测以来有键被按下过（不含鼠标）。"""
    try:
        get = ctypes.windll.user32.GetAsyncKeyState
    except Exception:
        return False
    for vk in range(0x08, 0xFF):
        if get(vk) & 0x8001:
            return True
    return False


def keyboard_quiet(need: float = IDLE_NEED, limit: float = IDLE_NEED) -> bool:
    """键盘连续松开 need 秒才返回 True。鼠标移动不影响结果。

    看到有键按着（或期间出现短按）就马上返回 False，不等满 limit。
    """
    clear_keyboard_edges()
    if keyboard_down():
        return False
    quiet_since = time.monotonic()
    deadline = time.monotonic() + limit
    while True:
        if keyboard_activity():
            return False
        if time.monotonic() - quiet_since >= need:
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.03)


def slow_keyboard_idle(need_system: float = 5.0, quiet_window: float = 2.5) -> bool:
    """慢查询（Rainy75 等）专用的发帧前空闲判定。

    1. 系统整体空闲 >= need_system 秒（默认 5 秒）：直接放行，零等待；
    2. 否则（用户在动鼠标或刚打完字）：要求键盘连续静默 quiet_window 秒
       （默认 2.5 秒），期间只要碰到任何键立刻放弃，避免在打字停顿的
       0.6 秒间隙里往接收器插帧造成高延迟。
    """
    gap = idle_seconds()
    if gap is not None and gap >= need_system:
        return True
    return keyboard_quiet(need=quiet_window, limit=quiet_window)
