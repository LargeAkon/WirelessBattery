# -*- coding: utf-8 -*-
"""【键盘】凌豹 LINGBAO K98"""
from __future__ import annotations

from providers.packs import base
from providers.packs.base import Ctx, Reading
from providers.packs.keyboard import _compx

MODEL_CODE = 0x0212


def match(ctx: Ctx) -> bool:
    if ctx.vid != _compx.VID or ctx.pid != _compx.PID:
        return False
    return bool(_compx.targets(ctx))


def probe(ctx: Ctx, force: bool = False) -> Reading | None:
    targets = _compx.targets(ctx)
    if not targets:
        return None
    key = ("lingbao-k98", ctx.phys)
    if base.cooled(key, force):
        return None

    for member in targets[:1]:
        dev = None
        try:
            dev = base.open_member(member)
            base.drain(dev)
            if not base.write(dev, _compx.frame(_compx.SESSION, 0x01)):
                continue
            session_read = None
            matched = False
            for _ in range(4):
                raw = base.read(dev, 300, _compx.LEN)
                if raw is None:
                    continue
                code = _compx.model_code(raw)
                if code is not None:
                    if code != MODEL_CODE:
                        break                # 是 F99 Pro / G75：让位
                    matched = True
                    continue
                hit = _compx.read(raw)
                if hit is not None and session_read is None:
                    session_read = hit
            if not matched:
                continue
            if session_read is not None:
                base.clear_fail(key)
                return Reading(session_read[0], session_read[1],
                               label="协议包·凌豹", model="凌豹 K98",
                               kind=base.KEYBOARD)
            for _ in range(2):
                if not base.write(dev, _compx.frame(_compx.QUERY, 0x01)):
                    continue
                for _ in range(4):
                    raw = base.read(dev, 300, _compx.LEN)
                    if raw is None:
                        continue
                    hit = _compx.read(raw)
                    if hit is not None:
                        base.clear_fail(key)
                        return Reading(hit[0], hit[1], label="协议包·凌豹",
                                       model="凌豹 K98", kind=base.KEYBOARD)
        except Exception:
            continue
        finally:
            base.close(dev)
    base.mark_fail(key)
    return None
