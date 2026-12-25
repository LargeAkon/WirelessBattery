# -*- coding: utf-8 -*-
"""一次扫描只向系统要一份 HID 清单，各通道共用。

原先每个通道各自 hid.enumerate()，点一次刷新就会同时躺着六七份
完整设备表。这里收成一份，并且只留下读电量真正用到的字段。
"""
from __future__ import annotations

from contextlib import contextmanager
import threading

_KEEP = (
    "path", "vendor_id", "product_id", "usage_page", "usage",
    "interface_number", "product_string", "manufacturer_string",
)
# 线程局部状态：防止后台扫描、诊断与添加设备线程并发时互相覆盖/清空清单
_state = threading.local()
# 全局可重入扫描锁：保护 hidapi 硬件读写与设备抢占状态
_SCAN_LOCK = threading.RLock()


def scan_lock() -> threading.RLock:
    return _SCAN_LOCK


def _load() -> list[dict]:
    try:
        import hid
    except Exception:
        return []
    try:
        raw = hid.enumerate()
    except Exception:
        return []
    from providers.hidpath import is_bluetooth

    # 只做 2.4G 接收器与 USB 有线：蓝牙路径（BTHENUM / BTHLE）在这里就挡掉，
    # 后面各通道不必再各自判断，也省得对着蓝牙设备白发查询帧。
    slim = [{key: info.get(key) for key in _KEEP} for info in raw
            if not is_bluetooth(info.get("path"))]
    del raw
    return slim


def devices() -> list[dict]:
    """扫描进行中返回本线程共享清单；单独调用时现查一份。"""
    current = getattr(_state, "current", None)
    if current is not None:
        return current
    return _load()


def claim(vid: int, pid: int, phys: str) -> None:
    """这只接收器本轮已经有读数，后面的通道不要再打开它。"""
    taken_set = getattr(_state, "taken", None)
    if taken_set is None or not vid or not phys:
        return
    from providers.hidpath import receiver_root
    taken_set.add((vid, pid, receiver_root(phys)))


def taken(vid: int, pid: int, phys: str) -> bool:
    """同一次扫描里，是否已经有别的识别方法读到了这只接收器。"""
    taken_set = getattr(_state, "taken", None)
    if not taken_set or not vid or not phys:
        return False
    from providers.hidpath import receiver_root
    return (vid, pid, receiver_root(phys)) in taken_set


@contextmanager
def shared():
    current = getattr(_state, "current", None)
    if current is not None:
        yield current
        return
    listed = _load()
    _state.current = listed
    _state.taken = set()
    try:
        yield listed
    finally:
        _state.current = None
        _state.taken = None
