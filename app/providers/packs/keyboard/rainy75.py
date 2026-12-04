# -*- coding: utf-8 -*-
"""【键盘】WOB Rainy75 V2"""
from __future__ import annotations

import time

from providers.packs import base
from providers.packs.base import Ctx, Reading

VID = 0x36B0
WIRED_PID = 0x3075
RECEIVER_PID = 0x3071
PAGE = 0xFF60
USAGE = 0x0061
IPS_CAP = 0x5536
UNKNOWN_LEVEL = 0xFFFF
# 报文 256 字节，report ID 0 由 hidapi 另占第 0 字节。
REPORT_DATA = 256

# 拉应答邮箱。字节与 protocol.mjs 的 ACK_READ 一致，不重新推算。
ACK_READ = bytes((0xBE, 0xE4, 0x0A, 0x84, 0x04, 0x00, 0x00, 0x34, 0x02, 0xED))


def match(ctx: Ctx) -> bool:
    if ctx.vid != VID or ctx.pid not in (WIRED_PID, RECEIVER_PID):
        return False
    return bool(ctx.pick(page_=PAGE, usage_=USAGE))


def command(op: int, field: int) -> bytes:
    """BE 1A 控制帧。没有附加数据时一共 11 字节，校验盖住下标 3 到 7。"""
    packet = bytearray(11)
    packet[0:8] = bytes((0xBE, 0x1A, 11, 0x0D, op & 0xFF, field & 0xFF, 0x00, 0x00))
    total = sum(packet[3:8]) & 0xFFFF
    packet[8] = total & 0xFF
    packet[9] = (total >> 8) & 0xFF
    packet[10] = 0xED
    return bytes(packet)


def pad(packet: bytes, length: int) -> bytes:
    """hidapi 写入时第 0 字节是 report ID。这只键盘的 ID 是 0。"""
    buf = bytearray(length)
    buf[1:1 + len(packet)] = packet
    return bytes(buf)


def parse_ack(raw: bytes):
    """应答 → (子命令, 状态, 数值)。头或校验不对就返回 None。"""
    if not raw:
        return None
    window = raw[:24]
    for off in range(0, max(1, len(window) - 13)):
        p = window[off:]
        if len(p) < 14:
            break
        if (p[0] != 0xBE or p[1] != 0xE4 or p[2] != 14 or p[3] != 0x84
                or p[4] != 4 or p[5] or p[6] or p[13] != 0xED):
            continue
        got = p[11] | (p[12] << 8)
        expect = sum(p[:11]) & 0xFFFF
        if got != expect and got != 0x0357:
            return None
        return p[7], p[8], p[9] | (p[10] << 8)
    return None


def battery_from(value: int):
    """0xFFFF 是「还没拿到电量」，不是 0%。"""
    if value == UNKNOWN_LEVEL:
        return None
    level = value & 0xFF
    if level > 100:
        return None
    return level, (value >> 8) == 1


def _report_size(member) -> int:
    reports = base.out_reports(member)
    size = reports.get(0) or base.io_lengths(member)[1]
    if size == REPORT_DATA:
        return REPORT_DATA + 1
    if size >= REPORT_DATA + 1:
        return size
    return 0


def _pull(dev, size: int):
    if not base.write(dev, pad(ACK_READ, size)):
        return None
    deadline = time.monotonic() + 0.28
    while time.monotonic() < deadline:
        raw = base.read(dev, 40, size)
        if not raw:
            continue
        hit = parse_ack(raw)
        if hit is not None:
            return hit
    return None


def _field(dev, size: int, field: int):
    if not base.write(dev, pad(command(11, field), size)):
        return None
    for _ in range(3):
        hit = _pull(dev, size)
        if hit is None:
            return None
        sub, status, value = hit
        if sub == 0x0D and status == (0xB0 + field) & 0xFF:
            return value
    return None


def probe(ctx: Ctx, force: bool = False) -> Reading | None:
    targets = ctx.pick(page_=PAGE, usage_=USAGE)
    if not targets:
        return None
    key = ("rainy75v2", ctx.phys)
    if base.cooled(key, force):
        return None

    for member in targets[:1]:
        size = _report_size(member)
        if not size:
            continue
        dev = None
        try:
            dev = base.open_member(member)
            base.drain(dev, limit=4)
            cap = _field(dev, size, 0)
            if base.deferred():
                return None
            if cap != IPS_CAP:
                continue
            raw_level = _field(dev, size, 2)
            if base.deferred():
                return None
            if raw_level is None:
                continue
            hit = battery_from(raw_level)
            if hit is None:
                continue
            base.clear_fail(key)
            wired = ctx.pid == WIRED_PID
            return Reading(
                hit[0], hit[1],
                label="协议包·Rainy75",
                model="Rainy75 V2",
                kind=base.KEYBOARD,
                transport="USB 有线" if wired else "2.4G 接收器",
            )
        except Exception:
            continue
        finally:
            base.close(dev)
    base.mark_fail(key)
    return None
