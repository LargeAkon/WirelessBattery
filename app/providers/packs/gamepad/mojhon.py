# -*- coding: utf-8 -*-
"""【手柄】墨将 烈风2 GALE2"""
from __future__ import annotations

from providers.packs import base
from providers.packs.base import Ctx, Reading

VID = 0xE2B7
USAGE_PAGE = 0xFFAB
REGISTER_BATTERY = 0x04
REGISTER_NAME = 0xE2


def match(ctx: Ctx) -> bool:
    if ctx.vid != VID:
        return False
    if not (ctx.pick(page_=USAGE_PAGE) or ctx.pick(usage_=USAGE_PAGE)):
        return False
    return any(_len_ok(m) for m in ctx.members)


def _len_ok(member) -> bool:
    ins, outs = base.io_lengths(member)
    return ins >= 64 and outs >= 64


def checksum(head: bytes) -> int:
    return sum(head) & 0xFF


def build_read(register: int) -> bytes:
    frame = bytearray(64)
    frame[0] = 0xA5
    frame[1] = 4
    frame[2] = register
    frame[3] = checksum(frame[:3])
    return bytes(frame)


def parse_frame(raw: bytes):
    """返回 (寄存器, 载荷) 或 None。"""
    if len(raw) < 4:
        return None
    offset = 0 if raw[0] in (0xA5, 0xA4) else (1 if len(raw) > 1 and raw[1] in (0xA5, 0xA4) else -1)
    if offset < 0:
        return None
    length = raw[offset + 1]
    if length < 4 or offset + length > len(raw):
        return None
    body = raw[offset:offset + length]
    if checksum(body[:-1]) != body[-1]:
        return None
    return body[2], body[3:-1]


def parse_reply(raw: bytes):
    hit = parse_frame(raw)
    if hit is None:
        return None
    register, payload = hit
    if register != REGISTER_BATTERY or not payload:
        return None
    percent = payload[0]
    if percent > 100:
        return None
    charging = payload[1] == 1 if len(payload) >= 2 else None
    return percent, charging


def probe(ctx: Ctx, force: bool = False) -> Reading | None:
    targets = ctx.pick(page_=USAGE_PAGE) or ctx.pick(usage_=USAGE_PAGE)
    if not targets:
        return None
    key = ("mojhon", ctx.phys)
    if base.cooled(key, force):
        return None

    for member in targets[:2]:
        dev = None
        try:
            dev = base.open_member(member)
            base.drain(dev)
            frame = build_read(REGISTER_BATTERY)
            # Windows 的报文长度比描述符多 1 字节，那一字节是填充，不是 report ID
            padding = 1 if len(frame) < 65 else 0
            if not base.write(dev, (b"\x00" * padding) + frame):
                continue
            hit = base.wait_for(dev, parse_reply, ms=1100, size=65)
            if hit is None:
                continue
            percent, charging = hit
            base.clear_fail(key)
            return Reading(percent, charging, label="协议包·墨将",
                           model="墨将 烈风2 GALE2", kind=base.GAMEPAD,
                           transport="2.4G 接收器 / 有线")
        except Exception:
            continue
        finally:
            base.close(dev)
    base.mark_fail(key)
    return None
