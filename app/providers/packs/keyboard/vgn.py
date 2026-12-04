# -*- coding: utf-8 -*-
"""【键盘】VGN V98 Pro"""
from __future__ import annotations

from providers.packs import base
from providers.packs.base import Ctx, Reading

VID = 0x320F
PID = 0x5088
PAGE = 0xFF1C
USAGE = 0x0092
RID = 0x04
MIN_OUT = 17
QUERY = bytes([0x00, 0x00, 0x1A, 0x06, 0x00, 0x00, 0x00])


def match(ctx: Ctx) -> bool:
    return _is_v98(ctx)


def _is_wob_name(name: str) -> bool:
    """Rainy75 / Wave75 与 V98 同号段，但只吃 Evision 的慢查询。"""
    folded = (name or "").upper().replace(" ", "")
    return any(k in folded for k in ("RAINY", "WAVE75", "WOB"))


def _is_v98(ctx: Ctx) -> bool:
    if ctx.vid != VID or ctx.pid != PID:
        return False
    # 名字已经说明是 WOB 键盘时，连描述符都不必读，更不能发 V98 的帧。
    if _is_wob_name(ctx.name):
        return False
    targets = ctx.pick(page_=PAGE, usage_=USAGE)
    if not any(base.io_lengths(m)[1] >= MIN_OUT for m in targets):
        return False
    name = (ctx.name or "").upper()
    # 只有名字里写了 V98 才发这只键盘的帧。
    # 「Wireless Gaming Keyboard」是 Rainy75 接收器的产品名，和 V98 同号，不能认。
    return "V98" in name


def build_query(length: int) -> bytes:
    frame = bytearray(max(length, len(QUERY) + 1))
    frame[0] = RID
    frame[1:1 + len(QUERY)] = QUERY
    return bytes(frame)


def parse(raw: bytes):
    if len(raw) <= 9:
        return None
    if raw[0] != RID or raw[3] != 0x1A:
        return None
    percent = raw[8]
    if percent > 100:
        return None
    return percent, raw[9] != 0


def probe(ctx: Ctx, force: bool = False) -> Reading | None:
    targets = ctx.pick(page_=PAGE, usage_=USAGE)
    if not targets:
        return None
    key = ("vgn-kb", ctx.phys)
    if base.cooled(key, force):
        return None

    for member in targets[:2]:
        dev = None
        try:
            dev = base.open_member(member)
            base.drain(dev)
            length = base.io_lengths(member)[1]
            if not base.write(dev, build_query(length)):
                continue
            hit = base.wait_for(dev, parse, ms=900, size=max(length, MIN_OUT))
            if hit is None:
                continue
            base.clear_fail(key)
            return Reading(hit[0], hit[1], label="协议包·VGN",
                           model="VGN V98 Pro", kind=base.KEYBOARD)
        except Exception:
            continue
        finally:
            base.close(dev)
    base.mark_fail(key)
    return None
