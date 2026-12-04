# -*- coding: utf-8 -*-
"""【手柄】北通 T9、鲲鹏 20 / 70"""
from __future__ import annotations

from providers.packs import base
from providers.packs.base import Ctx, Reading

VID_OLD = 0x20BC
VID_NEW = 0x20DD
VENDOR_PAGE = 0xFF00
BROADCAST_PAGE = 0x00FF

STATUS_RID = 0x02
STATUS_HEADER = 0x15
BATTERY_INDEX = 2
CHARGE_INDEX = 4
CHARGE_MASK = 0x0F

T9_RID = 0x04
T9_MIN_LEN = 24
T9_BATTERY_INDEX = 23
T9_FULL = 120
T9_NOT_LINKED = 0x50


def _is_betop_page(value: int) -> bool:
    return value in (VENDOR_PAGE, BROADCAST_PAGE)


def match(ctx: Ctx) -> bool:
    if ctx.vid not in (VID_OLD, VID_NEW):
        return False
    return any(_is_betop_page(base.page(m)) or _is_betop_page(base.usage(m))
               for m in ctx.members)


def _targets(ctx: Ctx) -> list[dict]:
    return [m for m in ctx.members
            if _is_betop_page(base.page(m)) or _is_betop_page(base.usage(m))]


def parse_t9(raw: bytes):
    for off in (0, 1):
        if len(raw) < off + T9_MIN_LEN:
            continue
        if raw[off] != T9_RID:
            continue
        value = raw[off + T9_BATTERY_INDEX]
        if value == 0 or value > T9_FULL:
            return None
        if value == T9_NOT_LINKED:
            return None                     # dongle 占位帧：手柄没连上
        percent = (value * 100 + T9_FULL // 2) // T9_FULL
        return percent, False
    return None


def parse_status(raw: bytes):
    for off in (0, 1):
        if len(raw) < off + CHARGE_INDEX + 1:
            continue
        if raw[off] != STATUS_RID or raw[off + 1] != STATUS_HEADER:
            continue
        percent = raw[off + BATTERY_INDEX]
        if percent == 0 or percent > 100:
            return None
        return percent, (raw[off + CHARGE_INDEX] & CHARGE_MASK) != 0
    return None


def parse_any(raw: bytes):
    return parse_status(raw) or parse_t9(raw)


def build_query(length: int) -> bytes:
    frame = bytearray(max(length, 2))
    frame[0] = STATUS_RID
    frame[1] = STATUS_HEADER
    return bytes(frame)


def _out_len(member) -> int:
    from providers import hidreports
    try:
        outs = hidreports.reports(member.get("path")).get("out", {})
    except Exception:
        return 0
    return max(outs.values()) if outs else 0


def _model(ctx: Ctx) -> str:
    text = (ctx.name or "").upper()
    for brand in ("BEITONG", "BETOP", "北通"):
        if text.startswith(brand):
            text = text[len(brand):].lstrip(" -_:：")
            break
    if " FOR " in text:
        text = text.split(" FOR ")[0]
    text = text.strip()
    return f"北通 {text}".strip() if text else "北通手柄"


def probe(ctx: Ctx, force: bool = False) -> Reading | None:
    targets = _targets(ctx)
    if not targets:
        return None
    key = ("betop", ctx.phys)
    if base.cooled(key, force):
        return None

    for member in targets[:2]:
        dev = None
        try:
            dev = base.open_member(member)
            hit = base.wait_for(dev, parse_any, ms=1200)
            if hit is None:
                length = _out_len(member)
                if length >= 2 and base.write(dev, build_query(length)):
                    hit = base.wait_for(dev, parse_any, ms=1000)
            if hit is None:
                continue
            base.clear_fail(key)
            return Reading(hit[0], hit[1], label="协议包·北通",
                           model=_model(ctx), kind=base.GAMEPAD,
                           transport="2.4G 接收器 / USB 有线")
        except Exception:
            continue
        finally:
            base.close(dev)
    base.mark_fail(key)
    return None
