# -*- coding: utf-8 -*-
"""HID 路径上的小工具：区分蓝牙、取出同一只接收器的实例号。"""
from __future__ import annotations


def path_text(path) -> str:
    if isinstance(path, bytes):
        return path.decode("utf-8", "ignore")
    return str(path or "")


def is_bluetooth(path) -> bool:
    text = path_text(path).upper()
    return "BTHENUM" in text or "BTHLE" in text or "BTHHFENUM" in text


def receiver_root(token: str) -> str:
    """同一只接收器的共同前缀。

    完整路径片段是 ``7&2a3b&0&0000``（实例、接口、集合）。
    协议包先去掉集合号，HID++ 再去掉接口号。按剩下几段对齐，
    三种写法都落到同一只接收器上，两只接收器不会撞在一起。
    """
    text = token or ""
    ampersands = text.count("&")
    if ampersands >= 3:
        return text.rsplit("&", 2)[0]
    if ampersands == 2:
        return text.rsplit("&", 1)[0]
    return text


_GENERIC_PRODUCT_WORDS = (
    "usb receiver", "2.4g receiver", "2.4g dongle", "wireless receiver",
    "receiver", "dongle", "hid-compliant", "usb 输入设备",
)


def phys_token(path) -> str:
    """同一只物理接收器的稳定片段。

    Windows HID 路径形如
    ``\\\\?\\HID#VID_046D&PID_C52B&MI_02#7&2a3b&0&0000#{...}``。
    中间那段在两只相同型号的接收器上不同，接口号则经常一样。
    """
    text = path_text(path)
    parts = text.split("#")
    if len(parts) >= 3:
        return parts[2].split("{")[0]
    return text


def instance_key(path) -> str:
    """同一接口上不同集合的共同前缀。最后一段是集合号，去掉之后才能配对。"""
    token = phys_token(path)
    if "&" in token:
        return token.rsplit("&", 1)[0]
    return token


def product_name(members: list[dict], vid: int, pid: int,
                 append_vid_pid_on_generic: bool = False) -> str:
    """从一组 HID 集合里挑最有辨识度的产品名。"""
    for info in members:
        product = (info.get("product_string") or "").strip()
        if product and not any(w in product.lower() for w in _GENERIC_PRODUCT_WORDS):
            return product
    for info in members:
        product = (info.get("product_string") or "").strip()
        if product:
            if append_vid_pid_on_generic:
                return f"{product} {vid:04X}:{pid:04X}"
            return product
    return f"无线设备 {vid:04X}:{pid:04X}"
