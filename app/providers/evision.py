# -*- coding: utf-8 -*-
"""Evision / VGN / VXE / ATK 的 2.4G 键盘，接收器 320F:5088。

查询帧 04，校验在第 1、2 字节，命令 1A。应答电量在第 8 字节（1–100），
第 9 字节是充电。电量 0 的回显丢掉。只发只读查询。
"""
from __future__ import annotations

import threading
import time

try:
    import hid
except Exception:  # pragma: no cover
    hid = None

from model import Device, KEYBOARD, MOUSE, HEADSET
from providers.hidlist import devices as hid_devices, taken as device_taken
from providers.hidpath import is_bluetooth, phys_token
from providers import inputidle
from providers.inputidle import IDLE_NEED, wait_idle

EVISION_VID = 0x320F
# 0x320F 是 Evision（ATK / VGN / VXE 共用）的厂商 ID。旗下型号极多：
# 键盘 VXE75/VXE99、鼠标 Dragonfly F1、R1、蜻蜓…… 换个型号就换个 PID，
# 按 PID 列白名单必然漏掉刚出的鼠标。所以只要 VID 对上就试：
# 协议不通时查询自己会超时退出，不会误报电量，代价只是首次多等一个往返。

REPORT_ID = 0x04
CMD_BATTERY = 0x1A
REPORT_LEN = 64          # 含报号

# 同一条命令有两套写法，实测两种都存在：
#   1) VGN / ATK HUB：arg=0，校验和 = ~sum(bytes[3:])
#   2) Rainy75 / Wave75：arg=6，校验和 = sum(bytes[3:])
# 两种都是只读查询。第二轮只在前一套没应答时才发，且最多各发一次。
FRAME_VARIANTS = ((0x00, True), (0x06, False))   # (arg, 校验和取反)

# 一轮最多发几帧。快路径 2 帧（VGN 写法 → WOB 写法），慢协议 1 帧。
MAX_FRAMES = 2
# 快路径每帧窗口：普通设备实测应答 <10ms，1.2 秒足够。
FAST_TIMEOUT = 1.2
# 慢协议窗口。Rainy75 的 2.4G 接收器要隔 1.5 秒重发，第一包真实应答
# 常常在 10 秒之后，只发一帧再等 14 秒会整段落空。窗口给到 20 秒。
SLOW_WINDOW = 20.0
# 慢协议重发间隔。上一帧还在转发时不要连发，1.5 秒一班。
SLOW_RESEND = 1.5
# 慢协议自动查询前的空闲要求：系统整机空闲 >= 5 秒立即发，否则要求键盘
# 连续 2.5 秒无按键，避开正常打字的 0.6~1.5 秒字间停顿。
SLOW_SYSTEM_IDLE = 5.0
SLOW_KEYBOARD_QUIET = 2.5
# 快路径两帧之间的间隔。这段时间不发帧，用户可以照常打字。
FAST_GAP = 0.8
# 每帧发出前最多为"用户停手"等这么久。等不到就整轮放弃 ——
# 连续打字时没必要一直等，下轮刷新再来就是了。
QUERY_IDLE_LIMIT = 1.5
# 慢查询和按键共用接收器上的同一条链路。键盘按着时不打开、打开后一按键
# 就关掉。鼠标不算：真应答要连续问大约 10 秒，看鼠标的话人一动就问不完。
# 读到之后隔多久再问，跟设置里的刷新间隔走，不单独写死。

# 读到过电量的设备多久允许再问一次。必须严格小于充电时的 30 秒刷新间隔，
# 否则充电中的定时刷新会全部落到冷却分支，读数又开始滞后。
COOLDOWN = 20
# 慢协议读到电量之后，下一次自动问要隔多久。跟设置里的刷新间隔走，
# 默认 10 分钟。scanner 每次扫描前会按当前设置改写。
_refresh_interval = 10 * 60
# 状态 0xFF：协议是对的，只是设备睡了。1 分钟后可以再问。
SLEEP_COOLDOWN = 60
# 慢探测也完全没应答：这台设备不吃这套协议，30 分钟内不再打扰。
FAIL_COOLDOWN = 1800
# 键盘类的"没应答"多半是它自己关着 / 睡着了。用户打开键盘后不该等半小时，
# 3 分钟后再试一次（慢探测有预算，一轮最多占用一次通道）。
KEYBOARD_MISS_COOLDOWN = 180
# 已确认的慢协议设备连续几次读不到就降级回快路径（设备可能已经换掉了）
SLOW_MISS_LIMIT = 3
# 一轮扫描最多补几次慢探测。慢探测一问答就占通道 5~12 秒，别的通道都在
# 它后面排队；一台键盘就够用了，多台时下一轮再轮。
SLOW_PROBE_PER_SCAN = 1

_cache: dict[str, tuple[float, float | None, bool, str]] = {}
# 失败/休眠后的下次允许重试时间戳。保留旧有效读数时不能丢掉冷却，
# 否则 seconds_until_slow_refresh() 会算出 0 秒，导致主程序 1ms 后立刻重问。
_next_retry: dict[str, float] = {}
# 确认过吃哪套写法：0 = VGN 标准，1 = WOB
_VARIANT: dict[str, int] = {}
# 确认走 WOB 那套慢协议的设备（key）
_SLOW_DEVICES: set[str] = set()
# 已确认慢协议设备的连续失手次数
_SLOW_MISS: dict[str, int] = {}
# 这一轮看见了 Rainy75 / 慢键盘，但因为用户正在输入没发帧，电量还是空的。
# 主程序过一会儿再扫一次；扫的时候仍然不发帧，直到真的停手。
_wob_waiting = False
# 程序退出时的协作取消事件：避免退出时仍卡在 Rainy75 的 20 秒慢等待里
_SHUTDOWN = threading.Event()


def request_stop() -> None:
    _SHUTDOWN.set()


def clear_stop() -> None:
    _SHUTDOWN.clear()


def wob_waiting() -> bool:
    return _wob_waiting


def set_refresh_interval(seconds: float) -> None:
    """慢协议下一次自动读取的间隔，单位秒。0 表示下次扫描就问。"""
    global _refresh_interval
    try:
        seconds = float(seconds)
    except (TypeError, ValueError):
        return
    if seconds >= 0:
        _refresh_interval = seconds


def seconds_until_slow_refresh() -> float | None:
    """距离下一次该问慢协议设备还有多久。没有已读到的慢设备时返回 None。"""
    now = time.monotonic()
    soonest: float | None = None
    for key in _SLOW_DEVICES:
        cached = _cache.get(key)
        if not cached or cached[1] is None:
            continue
        due = max(cached[0] + _refresh_interval, _next_retry.get(key, 0.0))
        remain = due - now
        if soonest is None or remain < soonest:
            soonest = remain
    if soonest is None:
        return None
    return max(0.0, soonest)


def _slow_may_send(force: bool) -> bool:
    """慢查询现在能不能打开设备。

    有键按着就不打开：厂商帧会把还在路上的 key-up 挤掉。自动刷新要求
    整机空闲 >= 5 秒，或键盘连续静默 >= 2.5 秒（鼠标移动不打断），避开
    打字/游戏中的短停顿。打开之后只要有按键，等待循环会立刻关掉设备。
    """
    if inputidle.keyboard_down():
        return False
    if force:
        return True
    return inputidle.slow_keyboard_idle(
        need_system=SLOW_SYSTEM_IDLE,
        quiet_window=SLOW_KEYBOARD_QUIET,
    )


def _frame(arg: int, inverted: bool) -> list[int]:
    body = bytes([CMD_BATTERY, arg]) + b"\x00" * 60
    total = sum(body) & 0xFFFF
    checksum = (total ^ 0xFFFF) if inverted else total
    return ([REPORT_ID, checksum & 0xFF, (checksum >> 8) & 0xFF, CMD_BATTERY, arg]
            + [0] * 59)


def _clean_name(product: str, manufacturer: str) -> str:
    name = (product or "").strip()
    for suffix in (" 2.4G Dongle", " 2.4G Receiver", " Wireless Receiver",
                   " Dongle", " Receiver", " 2.4G", " USB Receiver"):
        if name.lower().endswith(suffix.lower()):
            name = name[: -len(suffix)].strip()
    if not name:
        name = (manufacturer or "无线键盘").strip()
    return name


def _is_wob_name(name: str) -> bool:
    """Rainy75 / Wave75。回包要 5~12 秒，只吃 arg=6 那一帧。"""
    folded = (name or "").lower().replace(" ", "")
    return any(k in folded for k in ("rainy", "wave75", "wob"))


# 这两只号是 Rainy75 的有线口和 2.4G 接收器。产品名通常是
# 「Wireless Gaming Keyboard」，里面没有 Rainy 两个字。
_RAINY_PIDS = frozenset({0x5088, 0x5055})
_FAST_EVISION_NAMES = ("VXE", "VGN", "ATK")


def _needs_slow(name: str, vid: int, pid: int) -> bool:
    """这只接收器要不要直接走 Rainy75 的慢查询。

    名字里带 VXE / VGN / ATK 的是快回包键盘，不能拿去等 20 秒。
    名字里带 V98 的交给协议包。其余 5088 / 5055，包括
    Wireless Gaming Keyboard 和读不到名字的，都按 Rainy75 问。
    """
    if _is_wob_name(name):
        return True
    if vid != EVISION_VID or pid not in _RAINY_PIDS:
        return False
    folded = (name or "").upper()
    if "V98" in folded:
        return False
    if any(token in folded for token in _FAST_EVISION_NAMES):
        return False
    return True


def _classify(name: str, has_keyboard: bool, has_mouse: bool) -> str:
    low = name.lower()
    if any(k in low for k in ("mouse", "鼠标", "dragonfly", "蜻蜓", "f1 ", "r1 ")):
        return MOUSE
    if any(k in low for k in ("keyboard", "键盘", "vxe", "vgn", "atk", "s99", "n75",
                              "rainy", "wave75", "wob")):
        return KEYBOARD
    if any(k in low for k in ("headset", "耳机")):
        return HEADSET
    if has_keyboard and not has_mouse:
        return KEYBOARD
    if has_mouse and not has_keyboard:
        return MOUSE
    return KEYBOARD


def _endpoints() -> list[dict]:
    """返回该读电量的厂商端点。

    320F 是 Evision 自己的厂商号。别的品牌只要暴露 FF1C:0092，
    用的就是同一条查询，不再要求厂商号必须是 320F。
    """
    if hid is None:
        return []
    groups: dict[tuple, list[dict]] = {}
    interfaces = hid_devices()
    for info in interfaces:
        path = info.get("path")
        if not path or is_bluetooth(path):
            continue
        vid = info.get("vendor_id") or 0
        pid = info.get("product_id") or 0
        if not vid:
            continue
        groups.setdefault((vid, pid, phys_token(path)), []).append(info)

    # 键盘 / 鼠标 collection 与厂商电量 collection 的 phys_token 尾段不同
    # （最后是集合号），按原样分组会让"厂商口"那组看不到键盘用途 ——
    # 慢协议只给键盘试，判据必须按"同一只接收器"这一层汇总。
    usages_by_root: dict[tuple, set] = {}
    for (vid, pid, phys), infos in groups.items():
        root = (vid, pid, phys.rsplit("&", 2)[0])
        bucket = usages_by_root.setdefault(root, set())
        bucket.update({((i.get("usage_page") or 0), (i.get("usage") or 0))
                       for i in infos})

    out: list[dict] = []
    for key, infos in groups.items():
        vid = key[0]
        usages = {(i.get("usage_page") or 0, i.get("usage") or 0) for i in infos}
        has_keyboard = any(p == 0x0001 and u == 0x0006 for p, u in usages)
        has_mouse = any(p == 0x0001 and u == 0x0002 for p, u in usages)
        # 这只接收器是不是接着键盘。厂商 collection 自己看不到键盘用途，
        # 只有汇总同一物理设备的全部 collection 才知道 —— 慢协议只给键盘试。
        receiver_usages = usages_by_root.get(
            (vid, key[1], key[2].rsplit("&", 2)[0]), set())
        keyboard_hint = any(p == 0x0001 and u == 0x0006 for p, u in receiver_usages)
        ff = [i for i in infos
              if i.get("usage_page") == 0xFF1C and i.get("usage") == 0x0092]
        if ff:
            targets = ff
        elif vid == EVISION_VID:
            targets = [i for i in infos if (i.get("usage_page") or 0) >= 0xFF00][:1]
        else:
            continue
        for info in targets:
            item = dict(info)
            item["_has_keyboard"] = has_keyboard
            item["_has_mouse"] = has_mouse
            item["_keyboard_hint"] = keyboard_hint
            item["_vid_pid"] = (vid, key[1])
            item["_phys"] = key[2]
            out.append(item)
    return out


def _parse(reply: bytes):
    """回包 → (电量, 充电, 说明)。不是电量应答就返回 None。

    状态字节必须是 0 才认，宁可这一轮读不到，也不拿别的字段当电量。
    """
    if len(reply) < 10 or reply[0] != REPORT_ID or reply[3] != CMD_BATTERY:
        return None
    code = reply[7]
    level = reply[8]
    charging = reply[9] in (1, 2)
    if code == 0xFF:
        return None, False, "休眠"
    if code == 0 and 1 <= level <= 100:
        return float(level), charging, "正常"
    if code:
        return None, False, f"状态码 0x{code:02X}"
    return None


def _plan(key: str, slow: bool) -> list[tuple[int, float]]:
    """这一轮按顺序发哪几帧、每帧等多久。[(写法, 窗口秒)]。

    快路径：已确认写法的只发那一套；没确认过的先 VGN 再 WOB，各 1.2 秒。
    慢协议：只发一帧。WOB 键盘只认 arg=6，发 VGN 那套是白占一次
    5~12 秒的通道，而每多一帧就多一次按键排队 —— 慢探测绝不多发。
    """
    known = _VARIANT.get(key)
    if slow:
        return [(known if known is not None else 1, SLOW_WINDOW)]
    if known is not None:
        return [(known, FAST_TIMEOUT)]
    return [(0, FAST_TIMEOUT), (1, FAST_TIMEOUT)]


def _await_reply(dev, window: float, frame: list[int] | None = None,
                 resend: float = 0.0):
    """在窗口内等一帧电量应答。返回 ((电量, 充电) | None, 状态说明)。

    慢查询按 resend 秒重发。键盘一按就结束等待，调用方关掉设备，把链路还给
    按键。鼠标移动不打断：这一包真应答要好几秒才到。接收器先把查询原样弹回，
    电量字节是 0，这种回显直接丢掉，继续等后面那包真应答。
    """
    deadline = time.monotonic() + window
    next_send = time.monotonic() + resend if resend and frame is not None else None
    note = ""
    if resend:
        inputidle.clear_keyboard_edges()
    while time.monotonic() < deadline:
        if _SHUTDOWN.is_set():
            return None, "已取消"
        if resend and inputidle.keyboard_activity():
            return None, "用户输入中"
        if next_send is not None and time.monotonic() >= next_send:
            if inputidle.keyboard_activity():
                return None, "用户输入中"
            next_send = time.monotonic() + resend
            try:
                dev.write(frame)
            except Exception:
                return None, note
        try:
            data = dev.read(REPORT_LEN)
        except Exception:
            return None, note
        if not data:
            time.sleep(0.01)
            continue
        hit = _parse(bytes(data))
        if hit is None:
            continue
        level, charging, text = hit
        if level is not None:
            return (level, charging), note
        note = text          # 休眠 / 状态码，留作说明
    return None, note


def _query(path: bytes, key: str, slow: bool = False, force: bool = False):
    """返回 (电量, 是否充电, 状态说明)。

    任何一帧发出前都要先确认用户停手。等不到就返回"用户输入中"，
    由调用方放弃本轮 —— 不给缓存写失败，下轮刷新再试。

    慢协议在打开设备之前就判断。打开厂商集合再决定不发，帧虽然没写，
    句柄已经挂上同一条中断通道。
    """
    if slow and not _slow_may_send(force):
        return None, False, "用户输入中"
    dev = hid.device()
    try:
        dev.open_path(path)
    except Exception as exc:
        return None, False, f"打开失败: {exc}"
    try:
        dev.set_nonblocking(True)
        # 丢掉上一拍残留的应答，否则会读到"上一拍的电量"。
        for _ in range(16):
            try:
                if not dev.read(REPORT_LEN):
                    break
            except Exception:
                break

        order = _plan(key, slow)[:MAX_FRAMES]
        status = "未应答"
        for index, (variant, window) in enumerate(order):
            if index:
                # 间隔期不发帧，用户可以照常打字
                time.sleep(FAST_GAP)
            # 慢协议在打开前已经确认过，这里不再等 1 秒空隙就把帧发出去。
            if not slow and not wait_idle(need=IDLE_NEED, limit=QUERY_IDLE_LIMIT):
                return None, False, "用户输入中"
            arg, inverted = FRAME_VARIANTS[variant]
            frame = _frame(arg, inverted)
            try:
                dev.write(frame)
            except Exception as exc:
                return None, False, f"发送失败: {exc}"
            hit, note = _await_reply(
                dev, window, frame=frame if slow else None,
                resend=SLOW_RESEND if slow else 0.0,
            )
            if hit is not None:
                _VARIANT[key] = variant
                return hit[0], hit[1], "正常"
            if note:
                status = note
        return None, False, status
    finally:
        try:
            dev.close()
        except Exception:
            pass


def scan_evision(debug: list | None = None, force: bool = False) -> list[Device]:
    global _wob_waiting
    devices: list[Device] = []
    now = time.monotonic()
    _wob_waiting = False
    # 同一只接收器会在多个 collection 上暴露 FF1C:0092 / FFEF:0000（同一接口的
    # 不同 collection 各算一条）。它们共用一条中断通道，问第一条就够了：
    # 失败时问第二条也只是再占用一次通道，纯属给自己加延迟。
    # 去重键取到 (phys_root, interface_number) 这一层，不同接口仍然分别试。
    done: set[tuple] = set()
    # 本轮已经补过几次慢探测，见 SLOW_PROBE_PER_SCAN
    slow_probes = 0

    for info in _endpoints():
        if _SHUTDOWN.is_set():
            break
        vid, pid = info["_vid_pid"]
        phys = info.get("_phys") or ""
        # 协议包已经读到这只接收器时，不再发第二套查询。
        if device_taken(vid, pid, phys):
            continue
        phys_root = phys.rsplit("&", 2)[0]
        iface = info.get("interface_number")
        group_key = (vid, pid, phys_root, iface)
        if group_key in done:
            continue
        done.add(group_key)

        key = f"evision:{vid:04x}:{pid:04x}:{iface}:{phys}"
        raw_name = info.get("product_string") or ""
        maker = info.get("manufacturer_string") or ""
        name = _clean_name(raw_name, maker)
        # 产品名已经是 Rainy / Wave / WOB 时，不要先发 VGN 那一帧。
        # 那一帧会占掉接收器 5~12 秒的转发班次，紧接着的慢查询就赶不上回包。
        # 也不依赖键盘集合是否被分到同一组：厂商口单独枚举时看不到键盘用途。
        wob = _needs_slow(f"{raw_name} {maker} {name}", vid, pid)
        cached = _cache.get(key)
        # 读到过电量的：普通设备 20 秒，慢协议按设置里的刷新间隔。
        # 协议对但设备睡了按 1 分钟；慢探测也不应答的按 30 分钟。
        if cached and cached[1] is not None:
            cool = _refresh_interval if key in _SLOW_DEVICES else COOLDOWN
        elif cached and cached[3] == "休眠":
            cool = SLEEP_COOLDOWN
        elif cached and cached[3] == "未应答·键盘":
            cool = KEYBOARD_MISS_COOLDOWN
        else:
            cool = FAIL_COOLDOWN

        if not force and (
            (cached and now - cached[0] < cool)
            or now < _next_retry.get(key, 0.0)
        ):
            level, charging, status = (
                (cached[1], cached[2], cached[3]) if cached else (None, False, "冷却中")
            )
            if debug is not None:
                age = int(now - cached[0]) if cached else 0
                debug.append(f"[Evision] {name} 使用 {age}s 前读数")
        else:
            # 普通设备先走快路径。已经确认过、或产品名就是 WOB 键盘的，
            # 直接一帧慢查询，不再先发会被丢掉的 VGN 帧。
            slow = wob or key in _SLOW_DEVICES
            level, charging, status = _query(info["path"], key, slow=slow, force=force)

            # 快路径不应答、而这台设备挂着键盘接口 —— 很可能就是没写在
            # 产品名里的 WOB 键盘，同一轮补一次慢探测。
            # 1.5.42 把这一步推迟到"失败 5 分钟后"，失败又写 30 分钟冷却，
            # 结果启动扫描永远读不到、之后半小时间连问都不问，Rainy75 就消失了。
            # 只给键盘补：鼠标没必要陪着白占十几秒通道。
            if (level is None and not slow and status != "用户输入中"
                    and info.get("_keyboard_hint")
                    and slow_probes < SLOW_PROBE_PER_SCAN):
                slow_probes += 1
                level, charging, status = _query(info["path"], key, slow=True, force=force)
                slow = True

            if status == "用户输入中":
                # 让位：不发帧、不改上次读到的时间。外面过几秒再试，
                # 一直到真正读到为止，读到之后才按设置间隔重新计时。
                if wob or slow:
                    _wob_waiting = True
                if debug is not None:
                    debug.append(f"[Evision] {name} 用户正在输入，本轮跳过")
                cached = _cache.get(key)
                if cached and cached[1] is not None:
                    level, charging = cached[1], cached[2]
                else:
                    continue
            elif level is not None:
                _cache[key] = (now, level, charging, status)
                _next_retry.pop(key, None)
                if slow:
                    _SLOW_DEVICES.add(key)
                    _SLOW_MISS.pop(key, None)
                else:
                    # 快路径读到了：以前记成慢协议的，现在可以摘掉
                    _SLOW_DEVICES.discard(key)
                    _SLOW_MISS.pop(key, None)
            else:
                if slow:
                    # 慢协议也读不到：连续失手够多就降级回快路径
                    miss = _SLOW_MISS.get(key, 0) + 1
                    _SLOW_MISS[key] = miss
                    if miss >= SLOW_MISS_LIMIT:
                        _SLOW_DEVICES.discard(key)
                        _SLOW_MISS.pop(key, None)
                if status == "未应答" and (info.get("_keyboard_hint") or wob) and not cached:
                    # 从没读到过的键盘：可能只是它关着。冷却压到 3 分钟，
                    # 用户打开键盘后不用等半小时才被认出来。
                    status = "未应答·键盘"
                retry_wait = (
                    SLEEP_COOLDOWN if status == "休眠" else KEYBOARD_MISS_COOLDOWN
                )
                _next_retry[key] = now + retry_wait
                if cached:
                    # 读失败（休眠）沿用上次有效值，同时标注状态，
                    # 但由 _next_retry 挡住冷却期，避免下一拍立刻重问。
                    level, charging = cached[1], cached[2]
                    _cache[key] = (cached[0], cached[1], cached[2], status)
                else:
                    _cache[key] = (now, None, False, status)

        if debug is not None:
            debug.append(
                f"[Evision] {vid:04X}:{pid:04X} {name!r} 电量={level} "
                f"充电={charging} 状态={status}{'（慢协议）' if key in _SLOW_DEVICES else ''}"
            )

        # 查询超时说明这条口不说 Evision。休眠是设备应答过，仍然留下。
        if level is None and status != "休眠":
            continue
        devices.append(Device(
            key=key,
            name=name,
            kind=_classify(name, info["_has_keyboard"], info["_has_mouse"]),
            level=level,
            charging=charging,
            source="Evision 2.4G",
            transport="2.4G 接收器",
            raw={"state": status, "phys": phys, "vid_pid": f"{vid:04X}:{pid:04X}"},
            vid_pid=f"{vid:04X}:{pid:04X}",
        ))
    return devices
