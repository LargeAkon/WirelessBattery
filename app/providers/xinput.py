# -*- coding: utf-8 -*-
"""Xbox 无线手柄（仅 USB 无线接收器，不读蓝牙）：向系统要四档电量。

不打开 HID，也不发查询帧。Windows 自带 XInput，2.4G 接收器连上之后，
电量只在这个接口里，而且只有空 / 低 / 中 / 满。有线供电（0x01）没有电池档；
蓝牙手柄的 HID 路径已被 hidlist 过滤，这里只认非蓝牙 USB 对应的 XInput 槽位。
前面的通道已经读到百分比的同一只接收器，不再加一行。
"""
from __future__ import annotations

import ctypes
import re
from ctypes import wintypes

from model import GAMEPAD, Device
from providers.hidlist import devices as hid_devices, taken as device_taken
from providers.hidpath import path_text, phys_token, receiver_root

# 带电池的类型：碱性、镍氢、未知。断开和有线供电没有档位。
_WITH_BATTERY = frozenset({0x02, 0x03, 0xFF})
_GRADE = {0: "空", 1: "低", 2: "中", 3: "满"}
_IG = re.compile(r"IG_(\d+)", re.IGNORECASE)
_GENERIC_NAMES = {
    "",
    "controller",
    "xbox controller",
    "xbox 360 controller",
    "xbox wireless controller",
}


class _Gamepad(ctypes.Structure):
    _fields_ = (
        ("buttons", wintypes.WORD),
        ("left_trigger", wintypes.BYTE),
        ("right_trigger", wintypes.BYTE),
        ("thumb_lx", wintypes.SHORT),
        ("thumb_ly", wintypes.SHORT),
        ("thumb_rx", wintypes.SHORT),
        ("thumb_ry", wintypes.SHORT),
    )


class _State(ctypes.Structure):
    _fields_ = (
        ("packet", wintypes.DWORD),
        ("pad", _Gamepad),
    )


class _Battery(ctypes.Structure):
    _fields_ = (
        ("kind", wintypes.BYTE),
        ("level", wintypes.BYTE),
    )


_dll = None
_dll_tried = False


def grade_of(battery_type: int, battery_level: int) -> str | None:
    """电池类型和档位 → 空/低/中/满。没有电池读数时返回 None。"""
    if battery_type not in _WITH_BATTERY:
        return None
    return _GRADE.get(battery_level)


def _library():
    global _dll, _dll_tried
    if _dll_tried:
        return _dll
    _dll_tried = True
    for name in ("XInput1_4.dll", "XInput1_3.dll"):
        try:
            lib = ctypes.WinDLL(name)
        except OSError:
            continue
        lib.XInputGetState.argtypes = [wintypes.DWORD, ctypes.POINTER(_State)]
        lib.XInputGetState.restype = wintypes.DWORD
        lib.XInputGetBatteryInformation.argtypes = [
            wintypes.DWORD, wintypes.BYTE, ctypes.POINTER(_Battery),
        ]
        lib.XInputGetBatteryInformation.restype = wintypes.DWORD
        _dll = lib
        break
    return _dll


def _ig_index(path) -> int | None:
    """从非蓝牙 HID 路径里取出 IG_XX 序号（不限 <= 3，重连后常见 IG_04+）。"""
    match = _IG.search(path_text(path))
    if not match:
        return None
    return int(match.group(1))


def _display_name(product: str) -> str:
    text = (product or "").strip()
    if text.lower() in _GENERIC_NAMES:
        return "Xbox 手柄"
    return text


def _same_receiver_already_read(phys: str) -> bool:
    """这只 USB 设备上是否已经有别的通道读到了电量。"""
    root = receiver_root(phys)
    if not root:
        return False
    for info in hid_devices():
        other = phys_token(info.get("path"))
        if receiver_root(other) != root:
            continue
        vid = info.get("vendor_id") or 0
        pid = info.get("product_id") or 0
        if device_taken(vid, pid, other):
            return True
    return False


def _faces() -> dict[int, dict]:
    """非蓝牙 USB 手柄的 IG_XX 序号 → 对应的 HID 条目。

    hid_devices() 已经挡掉 BTHENUM / BTHLE，这里只会留下 USB 有线或 2.4G
    无线接收器产生的 XInput 兼容 HID。同一 IG_XX 有多条时优先留手柄接口。
    """
    grouped: dict[int, list[dict]] = {}
    for info in hid_devices():
        index = _ig_index(info.get("path"))
        if index is None:
            continue
        grouped.setdefault(index, []).append(info)

    chosen: dict[int, dict] = {}
    for index, members in grouped.items():
        def rank(info):
            page = info.get("usage_page") or 0
            use = info.get("usage") or 0
            named = bool((info.get("product_string") or "").strip())
            return (page == 0x0001 and use in (0x0004, 0x0005), named)

        chosen[index] = max(members, key=rank)
    return chosen


def _pair_usb_slots(
    faces: dict[int, dict],
    slots: dict[int, tuple[int, int]],
) -> list[tuple[int, dict, tuple[int, int]]]:
    """把在线的 XInput 槽位（0..3）配对到非蓝牙 USB 手柄接口。

    规则：
    1. 没有非蓝牙 IG_ 条目时直接返回空，绝不把蓝牙 Xbox 手柄漏进来；
    2. 槽位号与 IG_XX 恰好一致的优先直连配对（包括有线供电槽位，先把该
       IG_XX 占掉，避免蓝牙手柄借用有线手柄的 USB 接口名）；
    3. 其余未配对的槽位，再按序配对到剩余未占用的非蓝牙 IG_ 条目（解决
       Xbox 2.4G 接收器重连后出现 IG_04 或槽位偏移导致读不到的问题）。
    """
    if not faces or not slots:
        return []

    paired: list[tuple[int, dict, tuple[int, int]]] = []
    used_ig: set[int] = set()
    leftover_slots: list[int] = []

    for slot in sorted(slots):
        if slot in faces:
            used_ig.add(slot)
            paired.append((slot, faces[slot], slots[slot]))
        else:
            leftover_slots.append(slot)

    free_igs = [ig for ig in sorted(faces) if ig not in used_ig]
    for slot, ig in zip(leftover_slots, free_igs):
        paired.append((slot, faces[ig], slots[slot]))

    paired.sort(key=lambda item: item[0])
    return paired


def _battery(lib, index: int) -> tuple[int, int] | None:
    state = _State()
    if lib.XInputGetState(index, ctypes.byref(state)) != 0:
        return None
    info = _Battery()
    # 0 = 手柄本体，不读耳机插孔。
    if lib.XInputGetBatteryInformation(index, 0, ctypes.byref(info)) != 0:
        return None
    return int(info.kind), int(info.level)


def scan_xinput(debug: list | None = None, force: bool = False) -> list[Device]:
    del force  # 这一问不占 HID，没有冷却
    faces = _faces()
    if not faces:
        return []

    lib = _library()
    if lib is None:
        if debug is not None:
            debug.append("[XInput] 系统里没有 XInput")
        return []

    # 真正轮询全部 4 个 XInput 槽位，不再假设 dwUserIndex 一定等于 IG_XX
    slots: dict[int, tuple[int, int]] = {}
    for index in range(4):
        reading = _battery(lib, index)
        if reading is not None:
            slots[index] = reading

    found: list[Device] = []
    for index, info, reading in _pair_usb_slots(faces, slots):
        vid = info.get("vendor_id") or 0
        pid = info.get("product_id") or 0
        phys = phys_token(info.get("path"))
        name = _display_name(info.get("product_string") or "")
        if _same_receiver_already_read(phys):
            if debug is not None:
                debug.append(f"[XInput] {vid:04X}:{pid:04X} 已有百分比读数，跳过四档")
            continue
        grade = grade_of(*reading)
        if grade is None:
            if debug is not None:
                debug.append(
                    f"[XInput] #{index} {name} 类型={reading[0]} 档位={reading[1]} 不列出")
            continue
        found.append(Device(
            key=f"xinput:{index}:{vid:04X}:{pid:04X}:{phys}",
            name=name,
            kind=GAMEPAD,
            level=None,
            charging=False,
            grade=grade,
            source="XInput",
            transport="无线接收器",
            vid_pid=f"{vid:04X}:{pid:04X}",
            raw={"phys": phys, "state": "正常"},
        ))
        if debug is not None:
            debug.append(f"[XInput] {vid:04X}:{pid:04X} {name} 档位={grade}")
    return found
