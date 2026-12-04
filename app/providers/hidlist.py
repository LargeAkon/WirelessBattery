# -*- coding: utf-8 -*-
"""一次扫描只向系统要一份 HID 清单，各通道共用。

原先每个通道各自 hid.enumerate()，点一次刷新就会同时躺着六七份
完整设备表。这里收成一份，并且只留下读电量真正用到的字段。
"""
from __future__ import annotations

from contextlib import contextmanager

_KEEP = (
    "path", "vendor_id", "product_id", "usage_page", "usage",
    "interface_number", "product_string", "manufacturer_string",
)
_current: list[dict] | None = None
# 这一轮里已经由某一种识别方法读到的接收器。后面的通道只查询、不再打开。
_taken: set[tuple] | None = None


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
    """扫描进行中返回共享清单；单独调用时现查一份。"""
    if _current is not None:
        return _current
    return _load()


def claim(vid: int, pid: int, phys: str) -> None:
    """这只接收器本轮已经有读数，后面的通道不要再打开它。"""
    if _taken is None or not vid or not phys:
        return
    from providers.hidpath import receiver_root
    _taken.add((vid, pid, receiver_root(phys)))


def taken(vid: int, pid: int, phys: str) -> bool:
    """同一次扫描里，是否已经有别的识别方法读到了这只接收器。"""
    if not _taken or not vid or not phys:
        return False
    from providers.hidpath import receiver_root
    return (vid, pid, receiver_root(phys)) in _taken


@contextmanager
def shared():
    global _current, _taken
    if _current is not None:
        yield _current
        return
    listed = _load()
    _current = listed
    _taken = set()
    try:
        yield listed
    finally:
        _current = None
        _taken = None
