# -*- coding: utf-8 -*-
"""内置厂商协议库（数据）。

结构：
 known_ids [{"vid","pid","wired_pid"}] 已知接收器 ID
 match {"usage_page","usage","require_pid_hit"} 挑哪条 HID 接口
 request {"transport": write_read | feature_read | feature_write_read,
 "payload_hex", "out_len", "in_len", "report_id", "read_matching"}
 response {"markers":[[offset,byte]], "min_length", "exact_length",
 "status":{"offset","ok_values"},
 "level":{"offset","encoding","min","max","scale","add","mask"},
 "charging":{"offset","nonzero","when_charging","mask"}}
 sampling {"attempts","stable_count","request_timeout_ms","total_timeout_s","pick"}

外置协议放配置目录 `device_profiles/*.json`，同 id 整体覆盖内置，
`enabled: false` 表示移除。诊断页「手动适配」保存的就是这种文件。
"""
from __future__ import annotations

import json

BUILTIN_JSON = r"""{
 "asus-rog-mouse": {
 "known_ids": [
 {
 "pid": "",
 "vid": "0B05",
 "wired_pid": ""
 }
 ],
 "label": "华硕 ROG 鼠标（Keris AimPoint 等直连）",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 12 07",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 7,
 "status": {
 "offset": 1,
 "ok_values": [
 18
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "华硕 ROG"
 },
 "asus-rog-omni-kbd": {
 "known_ids": [
 {
 "pid": "1ACE",
 "vid": "0B05",
 "wired_pid": ""
 }
 ],
 "label": "华硕 ROG Omni 键盘（AZOTH 系）",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF00"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "02 12 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 9,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 14,
 "status": {
 "offset": 0,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "华硕 ROG"
 },
 "asus-rog-omni-mouse": {
 "known_ids": [
 {
 "pid": "1ACE",
 "vid": "0B05",
 "wired_pid": ""
 }
 ],
 "label": "华硕 ROG Omni 鼠标（HARPE/KERIS 系）",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "03 12 07",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 10
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 11,
 "status": {
 "offset": 0,
 "ok_values": [
 3
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "华硕 ROG"
 },
 "asus-rog-pelta": {
 "keywords": "ROG DELTA II PELTA 耳机 华硕",
 "known_ids": [
 {
 "pid": "1B84",
 "vid": "0B05",
 "wired_pid": ""
 },
 {
 "pid": "1B82",
 "vid": "0B05",
 "wired_pid": ""
 },
 {
 "pid": "1AFA",
 "vid": "0B05",
 "wired_pid": ""
 },
 {
 "pid": "1D41",
 "vid": "0B05",
 "wired_pid": ""
 }
 ],
 "label": "华硕 ROG 耳机（PELTA / DELTA II 系）",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF00"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "CC 12 07",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 7,
 "status": {
 "offset": 0,
 "ok_values": [
 204
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "华硕 ROG"
 },
 "asus-rog-speednova": {
 "keywords": "ROG 华硕 SPEEDNOVA 8K Harpe II Ace 龙鳞 2 Ace 鼠标",
 "known_ids": [
 {
 "pid": "1AD0",
 "vid": "0B05",
 "wired_pid": ""
 }
 ],
 "label": "华硕 ROG SPEEDNOVA 8K 鼠标（Harpe II Ace 等）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "03 12 07",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 10
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 11,
 "status": {
 "offset": 0,
 "ok_values": [
 3
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "华硕 ROG"
 },
 "atk-a87-pro": {
 "id": "atk-a87-pro",
 "keywords": "A87 PRO keyboard 键盘",
 "known_ids": [
 {
 "pid": "111F",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK A87 Pro 键盘",
 "match": {
 "usage": "0x0061",
 "usage_page": "0xFF60"
 },
 "notes": "",
 "request": {
 "in_len": 33,
 "out_len": 33,
 "payload_hex": "00 02 96 24",
 "read_matching": true,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "mask": 1,
 "nonzero": true,
 "offset": 5
 },
 "exact_length": 33,
 "level": {
 "offset": 4
 },
 "markers": [
 [
 1,
 2
 ],
 [
 2,
 150
 ],
 [
 3,
 36
 ]
 ],
 "min_length": 33
 },
 "sampling": {
 "attempts": 2,
 "pick": "last",
 "request_timeout_ms": 1200,
 "stable_count": 1,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-a9-air": {
 "known_ids": [
 {
 "pid": "1278",
 "vid": "373B",
 "wired_pid": "1293"
 }
 ],
 "label": "ATK A9 Air 大师+ / CompX 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 2,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-f1-family": {
 "keywords": "ATK F1 Pro Max F1 V3 F1 Ultimate 海王星 鼠标",
 "known_ids": [
 {
 "pid": "101B",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "101A",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "1015",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "1303",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "12A9",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "11D9",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "11E4",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "1085",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK F1 Pro Max / F1 V3 / F1 Ultimate 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-n9v2-ultimate": {
 "keywords": "N9 V2 ULTRA ULTIMATE 海王星 耳机",
 "known_ids": [
 {
 "pid": "1262",
 "vid": "373B",
 "wired_pid": ""
 },
 {
 "pid": "12D6",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK N9V2 ULTIMATE 耳机（海王星）",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF90"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "55 65 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 3,
 "when_charging": 3
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 2,
 "scale": 1.0
 },
 "min_length": 4,
 "status": {
 "offset": 1,
 "ok_values": [
 101
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-v75x": {
 "keywords": "ATK V75X Evision 键盘 有线",
 "known_ids": [
 {
 "pid": "5055",
 "vid": "320F",
 "wired_pid": ""
 }
 ],
 "label": "ATK V75X 键盘（USB 有线）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 01 00 1A",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 9
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-vxe-nordic54": {
 "known_ids": [
 {
 "pid": "1216",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK / VXE 无线鼠标 (Nordic 54)",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF05"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 7D 72 02 00 01 07 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 7,
 "scale": 1.0
 },
 "min_length": 8,
 "status": {
 "offset": 1,
 "ok_values": [
 114
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "atk-z87-keyboard": {
 "known_ids": [
 {
 "pid": "1012",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK Z87 / ATK 系列键盘",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 11 00 1A",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 9,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK"
 },
 "aula-f108": {
 "keywords": "狼蛛 AULA F108 Pro 键盘",
 "known_ids": [
 {
 "pid": "024F",
 "vid": "05AC",
 "wired_pid": ""
 }
 ],
 "label": "狼蛛 F108 Pro 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0061",
 "usage_page": "0xFF60"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 20 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 21",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 4,
 "scale": 1.0
 },
 "min_length": 5,
 "status": {
 "offset": 1,
 "ok_values": [
 32
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "狼蛛 AULA"
 },
 "aula-f99": {
 "keywords": "AULA F99 Pro 狼蛛 F99 键盘",
 "known_ids": [
 {
 "pid": "FA09",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "AULA F99 Pro 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "model_code": 344,
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "13 4A 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5E",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 6,
 "when_charging": 16
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 20,
 "status": {
 "offset": 4,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "狼蛛 AULA"
 },
 "beitong-kp40d": {
 "keywords": "北通 BEITONG KP40D 手柄 接收器",
 "known_ids": [
 {
 "pid": "515C",
 "vid": "20BC",
 "wired_pid": ""
 }
 ],
 "label": "北通 BEITONG KP40D 手柄（2.4G 接收器）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0003",
 "usage_page": "0x00FF"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "02 15",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 4,
 "when_charging": 81
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 2,
 "scale": 1.0
 },
 "min_length": 5,
 "status": {
 "offset": 0,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "北通 BEITONG"
 },
 "cherry-mx2-pro": {
 "known_ids": [
 {
 "pid": "01E0",
 "vid": "046A",
 "wired_pid": ""
 },
 {
 "pid": "01DE",
 "vid": "046A",
 "wired_pid": ""
 }
 ],
 "label": "CHERRY MX 2.0S WL Pro 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 20 00 1A 06",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 9,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "CHERRY"
 },
 "compx-ff02-17b": {
 "keywords": "ATK VXE 其他 未列型号",
 "known_ids": [
 {
 "pid": "",
 "vid": "373B",
 "wired_pid": ""
 }
 ],
 "label": "ATK / VXE 其他鼠标（自动识别）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "ATK / VXE"
 },
 "dareu-a950-air": {
 "keywords": "DAREU 达尔优 A950",
 "known_ids": [
 {
 "pid": "1175",
 "vid": "260D",
 "wired_pid": ""
 }
 ],
 "label": "达尔优 A950 AIR V2 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 7,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 5,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "达尔优 DAREU"
 },
 "darkrim-shadow": {
 "keywords": "影弑 DARKRIM 耳机",
 "known_ids": [
 {
 "pid": "6901",
 "vid": "3654",
 "wired_pid": ""
 }
 ],
 "label": "寸渊影弑 DARKRIM SHADOW 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 FE 00 10 00 02 00 00 03 00 09 01 00 E2 3C",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "mask": 128,
 "nonzero": true,
 "offset": 12
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "mask": 127,
 "max": 100,
 "min": 0,
 "offset": 12,
 "scale": 1.0
 },
 "min_length": 15,
 "status": {
 "offset": 10,
 "ok_values": [
 1
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "寸渊影弑 DARKRIM"
 },
 "delux-gh8k": {
 "keywords": "DELUX 多彩 GH8K M900 Ultra 鼠标 接收器",
 "known_ids": [
 {
 "pid": "FB26",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "多彩 DELUX GH8K / M900 Ultra 2.4G 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 17,
 "status": {
 "offset": 2,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "多彩 DELUX"
 },
 "eweadn-s9pro": {
 "known_ids": [
 {
 "pid": "1026",
 "vid": "372E",
 "wired_pid": ""
 }
 ],
 "label": "前行者 EWEADN S9 PRO 8K 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFF00"
 },
 "notes": "",
 "request": {
 "in_len": 64,
 "out_len": null,
 "payload_hex": "03 20 50 00 00 4F 81",
 "report_id": 3,
 "transport": "feature_write_read"
 },
 "response": {
 "charging": {
 "mask": 128,
 "nonzero": true,
 "offset": 6
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "mask": 127,
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 7,
 "status": {
 "offset": 1,
 "ok_values": [
 80
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "前行者 EWEADN"
 },
 "ganss-gs3104": {
 "keywords": "高斯 GANSS GS3104T Pro 键盘",
 "known_ids": [
 {
 "pid": "024F",
 "vid": "05AC",
 "wired_pid": ""
 }
 ],
 "label": "高斯 GS3104T-Pro 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0061",
 "usage_page": "0xFF60"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 20 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 21",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 4,
 "scale": 1.0
 },
 "min_length": 5,
 "status": {
 "offset": 1,
 "ok_values": [
 32
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "高斯 GANSS"
 },
 "hecate-g3m": {
 "keywords": "HECATE 漫步者 G3M Pro 鼠标",
 "known_ids": [
 {
 "pid": "706E",
 "vid": "320F",
 "wired_pid": ""
 }
 ],
 "label": "HECATE G3M Pro 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 00 00 1A 06",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 9,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HECATE 漫步者"
 },
 "hecate-g5m": {
 "keywords": "漫步者 HECATE G5M",
 "known_ids": [
 {
 "pid": "D00B",
 "vid": "35BB",
 "wired_pid": ""
 }
 ],
 "label": "HECATE G5M Pro 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 00 00 1A",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 9,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HECATE 漫步者"
 },
 "hitscan-hyperlight": {
 "keywords": "Hitscan Hyperlight 鼠标",
 "known_ids": [
 {
 "pid": "0200",
 "vid": "3770",
 "wired_pid": ""
 },
 {
 "pid": "0100",
 "vid": "3770",
 "wired_pid": ""
 }
 ],
 "label": "Hitscan Hyperlight 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "Hitscan"
 },
 "hyperx-alpha2": {
 "known_ids": [
 {
 "pid": "08BE",
 "vid": "03F0",
 "wired_pid": ""
 }
 ],
 "label": "HyperX Cloud Alpha 2 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0xFF00",
 "usage_page": "0xFF13"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "50 02",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 2,
 "scale": 1.0
 },
 "min_length": 3,
 "status": {
 "offset": 0,
 "ok_values": [
 81
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HyperX"
 },
 "hyperx-cloud-alpha-wireless": {
 "known_ids": [
 {
 "pid": "098D",
 "vid": "03F0",
 "wired_pid": ""
 }
 ],
 "label": "HyperX Cloud Alpha Wireless 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0202",
 "usage_page": "0xFF43"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "21 BB 0B",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": null
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 3,
 "scale": 1.0
 },
 "min_length": 4,
 "status": {
 "offset": 2,
 "ok_values": [
 11
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HyperX"
 },
 "hyperx-cloud-iii-s-02cc": {
 "id": "hyperx-cloud-iii-s-02cc",
 "keywords": "Cloud III S 02CC 耳机",
 "known_ids": [
 {
 "pid": "02CC",
 "vid": "03F0",
 "wired_pid": ""
 }
 ],
 "label": "HyperX Cloud III S (Receiver 02CC)",
 "match": {
 "usage": "0x0001",
 "usage_page": "0x01C0"
 },
 "notes": "",
 "request": {
 "payload_hex": "0C 02 03 01 00 06",
 "read_matching": true,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": null
 },
 "level": {
 "offset": 6
 },
 "markers": [
 [
 0,
 12
 ],
 [
 1,
 2
 ],
 [
 2,
 3
 ],
 [
 5,
 6
 ]
 ],
 "min_length": 7
 },
 "sampling": {
 "attempts": 2,
 "pick": "last",
 "request_timeout_ms": 1200,
 "stable_count": 1,
 "total_timeout_s": 4.5
 },
 "vendor": "HyperX"
 },
 "hyperx-cloud2-wireless": {
 "known_ids": [
 {
 "pid": "0696",
 "vid": "03F0",
 "wired_pid": ""
 },
 {
 "pid": "018B",
 "vid": "03F0",
 "wired_pid": ""
 }
 ],
 "label": "HyperX Cloud II Wireless 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0303",
 "usage_page": "0xFF90"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "06 FF BB 02",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 7,
 "scale": 1.0
 },
 "min_length": 8,
 "status": {
 "offset": 3,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HyperX"
 },
 "hyperx-cloud3-wireless": {
 "known_ids": [
 {
 "pid": "05B7",
 "vid": "03F0",
 "wired_pid": ""
 },
 {
 "pid": "0C9D",
 "vid": "03F0",
 "wired_pid": ""
 },
 {
 "pid": "0FCC",
 "vid": "03F0",
 "wired_pid": ""
 },
 {
 "pid": "0995",
 "vid": "03F0",
 "wired_pid": ""
 },
 {
 "pid": "0795",
 "vid": "03F0",
 "wired_pid": ""
 }
 ],
 "label": "HyperX Cloud III / II Core Wireless 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFF13"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "66 89",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 4,
 "scale": 1.0
 },
 "min_length": 5,
 "status": {
 "offset": 1,
 "ok_values": [
 137,
 13
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "HyperX"
 },
 "imecoo-p1": {
 "known_ids": [
 {
 "pid": "FB34",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "IMECOO P1 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 2,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "IMECOO"
 },
 "leobog-hi75c": {
 "keywords": "LEOBOG 凌咖 Hi75c HI98PRO 键盘",
 "known_ids": [
 {
 "pid": "FA09",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "LEOBOG Hi75c Pro / HI98PRO 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "13 4A 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5E",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 6,
 "when_charging": 16
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 20,
 "status": {
 "offset": 4,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "LEOBOG"
 },
 "lingbao-k98": {
 "keywords": "凌豹 K98 LINGBAO K98 键盘",
 "known_ids": [
 {
 "pid": "FA09",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "凌豹 K98 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "model_code": 530,
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "13 4A 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5E",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 6,
 "when_charging": 16
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 20,
 "status": {
 "offset": 4,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "凌豹 Lingbao"
 },
 "lingbao-m1pro": {
 "known_ids": [
 {
 "pid": "052F",
 "vid": "088D",
 "wired_pid": ""
 }
 ],
 "label": "凌豹 M1 Pro 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFF00"
 },
 "notes": "",
 "request": {
 "in_len": 33,
 "out_len": null,
 "payload_hex": "0F",
 "report_id": 15,
 "transport": "feature_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 18,
 "scale": 1.0
 },
 "min_length": 19,
 "status": {
 "offset": 19,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "凌豹 Lingbao"
 },
 "lingbao-m5pro": {
 "keywords": "LINGBAO M5PRO 凌豹",
 "known_ids": [
 {
 "pid": "402D",
 "vid": "3151",
 "wired_pid": ""
 }
 ],
 "label": "凌豹 M5PRO Max 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFFFF"
 },
 "notes": "",
 "request": {
 "in_len": 65,
 "out_len": null,
 "payload_hex": "00 F7",
 "report_id": 0,
 "transport": "feature_write_read"
 },
 "response": {
 "charging": {
 "offset": 5,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 3,
 "scale": 1.0
 },
 "min_length": 6,
 "status": {
 "offset": 4,
 "ok_values": [
 1
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "凌豹 Lingbao"
 },
 "mchose-a7-v3": {
 "keywords": "K7 V2 Ultra+ A7 V3 迈丛",
 "known_ids": [
 {
 "pid": "1018",
 "vid": "3837",
 "wired_pid": ""
 },
 {
 "pid": "1014",
 "vid": "3837",
 "wired_pid": ""
 }
 ],
 "label": "迈丛 A7 V3 Pro / Ultra+ 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "4D 01 01 00 00 09 00 00 08",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 19
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 20,
 "scale": 1.0
 },
 "min_length": 21,
 "status": {
 "offset": 5,
 "ok_values": [
 9
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "迈丛 MCHOSE"
 },
 "mchose-g7": {
 "keywords": "MCHOSE 迈丛 G7 YJX 鼠标",
 "known_ids": [
 {
 "pid": "2255",
 "vid": "A8A5",
 "wired_pid": ""
 }
 ],
 "label": "迈丛 MCHOSE G7 鼠标（YJX-CHIP）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0010",
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 55 30 A5 0B 2E 01 01 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 9
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 0,
 "ok_values": [
 170
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "迈丛 MCHOSE"
 },
 "mchose-kb": {
 "keywords": "迈丛 G75 MCHOSE G75 Z75S K99 GX87 键盘",
 "known_ids": [
 {
 "pid": "FA09",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "01BB",
 "vid": "258A",
 "wired_pid": ""
 }
 ],
 "label": "迈丛 G75 Pro / Z75S / K99 / GX87 / G75 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "13 4A 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5E",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 6,
 "when_charging": 16
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 20,
 "status": {
 "offset": 4,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "迈丛 MCHOSE"
 },
 "mchose-v9-headset": {
 "keywords": "V9 PRO X9 迈丛 MCHOSE",
 "known_ids": [
 {
 "pid": "600A",
 "vid": "3837",
 "wired_pid": ""
 },
 {
 "pid": "385D",
 "vid": "291D",
 "wired_pid": ""
 }
 ],
 "label": "迈丛 V9 Turbo+ 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF90"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "55 65 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 3,
 "when_charging": 3
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 2,
 "scale": 1.0
 },
 "min_length": 4,
 "status": {
 "offset": 1,
 "ok_values": [
 101
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "迈丛 MCHOSE"
 },
 "moondrop-gm01": {
 "known_ids": [
 {
 "pid": "0133",
 "vid": "35D8",
 "wired_pid": ""
 }
 ],
 "label": "水月雨 GM01 Pro 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "4B 80 27 00",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 9,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 0,
 "ok_values": [
 75
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "水月雨 MOONDROP"
 },
 "pulsar-x2": {
 "keywords": "Pulsar 派世 X2 V2 Mini CrazyLight Link 8K 鼠标",
 "known_ids": [
 {
 "pid": "F508",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "F507",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "5406",
 "vid": "3710",
 "wired_pid": ""
 },
 {
 "pid": "3414",
 "vid": "3710",
 "wired_pid": ""
 },
 {
 "pid": "5501",
 "vid": "3710",
 "wired_pid": ""
 }
 ],
 "label": "Pulsar X2 系 / Link 8K 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "Pulsar 派世"
 },
 "rainy75-keyboard": {
 "keywords": "Rainy 75 WOB 键盘",
 "known_ids": [
 {
 "pid": "5088",
 "vid": "320F",
 "wired_pid": ""
 }
 ],
 "label": "Rainy 75 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 20 00 1A 06",
 "read_matching": true,
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 9
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "last",
 "request_timeout_ms": 1200,
 "stable_count": 1,
 "total_timeout_s": 4.5
 },
 "vendor": "WOB / Rainy75"
 },
 "scyrox-8k": {
 "keywords": "Scyrox 8K 接收器 鼠标",
 "known_ids": [
 {
 "pid": "F517",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "Scyrox 8K 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "Scyrox"
 },
 "taidu-tsg809": {
 "keywords": "VGN 蜻蜓 Dragonfly3 SE 钛度 TAIDU",
 "known_ids": [
 {
 "pid": "",
 "vid": "A8A5",
 "wired_pid": ""
 },
 {
 "pid": "",
 "vid": "A8A4",
 "wired_pid": ""
 },
 {
 "pid": "",
 "vid": "3A37",
 "wired_pid": ""
 }
 ],
 "label": "钛度 TSG809 / HJSDZHI S1-V2 鼠标（YJX-CHIP）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x10",
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 55 30 A5 0B 2E 01 01 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 10,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 9,
 "scale": 1.0
 },
 "min_length": 11,
 "status": {
 "offset": 1,
 "ok_values": [
 170
 ]
 }
 },
 "vendor": "钛度 TAIDU"
 },
 "vaxee-3057": {
 "known_ids": [
 {
 "pid": "1001",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1002",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "0005",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "2001",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1003",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1004",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1005",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1006",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1007",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1008",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1009",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1010",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1011",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1012",
 "vid": "3057",
 "wired_pid": ""
 },
 {
 "pid": "1013",
 "vid": "3057",
 "wired_pid": ""
 }
 ],
 "label": "VAXEE / ZYGEN 无线鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x01",
 "usage_page": "0xFF05"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "0E A5 0B 01 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 20,
 "min": 0,
 "offset": 5,
 "scale": 5.0
 },
 "min_length": 6,
 "status": {
 "offset": 2,
 "ok_values": [
 11
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VAXEE"
 },
 "vgn-beiying-kb": {
 "keywords": "VGN 北影 beiying 键盘",
 "known_ids": [
 {
 "pid": "024F",
 "vid": "258A",
 "wired_pid": ""
 },
 {
 "pid": "027F",
 "vid": "258A",
 "wired_pid": ""
 },
 {
 "pid": "027B",
 "vid": "258A",
 "wired_pid": ""
 },
 {
 "pid": "2A01",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "2A02",
 "vid": "391D",
 "wired_pid": ""
 }
 ],
 "label": "VGN 北影 2.4G 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x02",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "13 4A 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5E",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 6,
 "when_charging": 16
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 5,
 "scale": 1.0
 },
 "min_length": 20,
 "status": {
 "offset": 4,
 "ok_values": [
 2
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-dragonfly3": {
 "keywords": "VGN 蜻蜓 Dragonfly3 SE 鼠标",
 "known_ids": [
 {
 "pid": "1A01",
 "vid": "391D",
 "wired_pid": ""
 }
 ],
 "label": "VGN 蜻蜓 Dragonfly3 SE 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x10",
 "usage_page": "0xFF01"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 55 30 A5 0B 2E 01 01 01",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 10,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 9,
 "scale": 1.0
 },
 "min_length": 11,
 "status": {
 "offset": 1,
 "ok_values": [
 170
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-f1-kc2": {
 "known_ids": [
 {
 "pid": "1A23",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1026",
 "vid": "391D",
 "wired_pid": ""
 }
 ],
 "label": "VGN 蜻蜓 F1 V5 Turbo+ 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0001",
 "usage_page": "0xFFC1"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "B3 06",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "mask": 128,
 "nonzero": true,
 "offset": 20
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "mask": 127,
 "max": 100,
 "min": 0,
 "offset": 20,
 "scale": 1.0
 },
 "min_length": 21,
 "status": {
 "offset": 1,
 "ok_values": [
 6
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-f1-moba-f503": {
 "keywords": "VGN 蜻蜓 F1 Moba F503 Dragonfly 鼠标",
 "known_ids": [
 {
 "pid": "F503",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "VGN 蜻蜓 F1 Moba F503 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-f1-pro": {
 "keywords": "VGN 蜻蜓 F1 Pro Dragonfly 鼠标",
 "known_ids": [
 {
 "pid": "F505",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "VGN 蜻蜓 F1 Pro 鼠标（4K 接收器）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-f2-compx": {
 "keywords": "VGN 蜻蜓 F2 大师 Dragonfly 鼠标",
 "known_ids": [
 {
 "pid": "FB56",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "FB57",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "VGN 蜻蜓 F2 大师+ 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-ryms": {
 "keywords": "VGN 蜻蜓 Dragonfly ryMs Y2 F1 F2 3 Pro Max Ultra 接收器 鼠标",
 "known_ids": [
 {
 "pid": "1A04",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1A08",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1A13",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1A25",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1A2B",
 "vid": "391D",
 "wired_pid": ""
 },
 {
 "pid": "1A41",
 "vid": "391D",
 "wired_pid": ""
 }
 ],
 "label": "VGN ryMs 2.4G 接收器（蜻蜓 3 Pro Max / Y2 V2 Pro Max / F1 V2 Pro Max / 3 Ultra / F1 V5 Ultra / F2 V2 Ultra）",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFFFF"
 },
 "notes": "",
 "request": {
 "in_len": 65,
 "out_len": null,
 "payload_hex": "00 F7 00 00 00 00 00 00 08",
 "report_id": 0,
 "transport": "feature_write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 3,
 "scale": 1.0
 },
 "min_length": 6,
 "status": {
 "offset": 1,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vgn-v98-kb": {
 "keywords": "VGN V98 Pro 键盘",
 "known_ids": [
 {
 "pid": "5088",
 "vid": "320F",
 "wired_pid": ""
 }
 ],
 "label": "VGN V98 Pro 键盘",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0092",
 "usage_page": "0xFF1C"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "04 00 00 1A 06",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "offset": 9,
 "when_charging": 1
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 8,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 3,
 "ok_values": [
 26
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VGN"
 },
 "vxe-r1-family": {
 "keywords": "VXE R1 Pro Max R1 SE R1 SE+ 鼠标",
 "known_ids": [
 {
 "pid": "F58A",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "F58C",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "F58E",
 "vid": "3554",
 "wired_pid": ""
 },
 {
 "pid": "F58F",
 "vid": "3554",
 "wired_pid": ""
 }
 ],
 "label": "VXE R1 Pro Max / R1 SE 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": "0x0002",
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 10,
 "status": {
 "offset": 1,
 "ok_values": [
 4
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VXE"
 },
 "vxe-v3-nk": {
 "keywords": "VXE V3 蜻蜓 V3 Dragonfly R1 Nearlink 星闪 NANO 鼠标",
 "known_ids": [
 {
 "pid": "10C9",
 "vid": "373B",
 "wired_pid": "10C7"
 }
 ],
 "label": "VXE V3 NK / R1 Nearlink 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF02"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 7
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 7,
 "status": {
 "offset": 2,
 "ok_values": [
 0
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "VXE"
 },
 "x7-crociris": {
 "known_ids": [
 {
 "pid": "AA20",
 "vid": "36F9",
 "wired_pid": ""
 }
 ],
 "label": "CROCIRIS X7 Receiver 8K 鼠标",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF0A"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "00 AA 12 00 00",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "charging": {
 "nonzero": true,
 "offset": 5
 },
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 6,
 "scale": 1.0
 },
 "min_length": 7,
 "status": {
 "offset": 1,
 "ok_values": [
 85
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "CROCIRIS"
 },
 "xiberia-t7": {
 "keywords": "XIBERIA T7 耳机",
 "known_ids": [
 {
 "pid": "",
 "vid": "36F9",
 "wired_pid": ""
 }
 ],
 "label": "西伯利亚 T7 / T7 GT 耳机",
 "match": {
 "require_pid_hit": false,
 "usage": null,
 "usage_page": "0xFF00"
 },
 "notes": "",
 "request": {
 "in_len": null,
 "out_len": null,
 "payload_hex": "55 65 00 00",
 "report_id": null,
 "transport": "write_read"
 },
 "response": {
 "level": {
 "add": 0,
 "encoding": "u8",
 "max": 100,
 "min": 0,
 "offset": 3,
 "scale": 1.0
 },
 "min_length": 4,
 "status": {
 "offset": 0,
 "ok_values": [
 85
 ]
 }
 },
 "sampling": {
 "attempts": 3,
 "pick": "mode_nonzero",
 "request_timeout_ms": 1200,
 "stable_count": 2,
 "total_timeout_s": 4.5
 },
 "vendor": "西伯利亚 XIBERIA"
 }
}"""

BUILTIN: dict = json.loads(BUILTIN_JSON)
del BUILTIN_JSON
