# -*- coding: utf-8 -*-
"""核心模块单元测试（仅依赖标准库 unittest）。"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

import autodiag  # noqa: E402
import config  # noqa: E402
import profiles  # noqa: E402
import theme  # noqa: E402
import trayplace  # noqa: E402
import uninstall_helper  # noqa: E402
from model import Device, KEYBOARD, MOUSE  # noqa: E402
from providers import hid_desc, hidlist, oem  # noqa: E402
from scanner import Scanner  # noqa: E402


class TestCoreFixes(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="wb_core_test_")
        self._orig_appdata = os.environ.get("APPDATA")
        os.environ["APPDATA"] = self._tmp.name
        profiles.invalidate()

    def tearDown(self) -> None:
        if self._orig_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = self._orig_appdata
        profiles.invalidate()
        self._tmp.cleanup()

    def test_card_show_event_starts_anchor_watch(self) -> None:
        from PySide6.QtWidgets import QApplication
        from ui.card import CardWindow

        app = QApplication.instance() or QApplication([])
        self.assertIsNotNone(app)
        cfg = config.Config()
        card = CardWindow(cfg)
        try:
            card.show()
            self.assertTrue(card._anchor_watch.isActive())
        finally:
            card.hide()
            card.deleteLater()

    def test_remember_key_prefix_and_override_compat(self) -> None:
        profile = {
            "id": "demo-mouse",
            "label": "Demo Mouse",
            "vendor": "Demo",
            "keywords": "",
            "notes": "",
            "request": {
                "transport": "write_read",
                "payload": b"\x08\x04",
                "out_len": 17,
                "in_len": 17,
                "report_id": None,
                "read_matching": False,
            },
            "response": {
                "min_length": 7,
                "exact_length": None,
                "markers": [],
                "status": {"offset": None, "ok_values": [0]},
                "level": {"offset": 6, "encoding": "u8", "min": 0, "max": 100, "scale": 1.0, "add": 0.0, "mask": None},
                "charging": {"offset": None, "nonzero": True, "when_charging": None, "mask": None},
            },
            "sampling": {"attempts": 3, "stable_count": 2, "request_timeout_ms": 500, "total_timeout_s": 3.0, "pick": "mode_nonzero"},
        }
        receiver = {
            "vid_pid": "1234:5678",
            "paths": [b"\\\\?\\HID#VID_1234&PID_5678&MI_01#7&abcd&0&0000#{4d1e55b2}"],
        }
        key, label = autodiag.remember(receiver, profile, 0xFF02, 0x0002, name="我的鼠标")
        self.assertTrue(key.startswith("added:demo-mouse:1234:5678:"))
        self.assertEqual(label, "我的鼠标")

        cfg = config.Config()
        # 兼容旧版 profile: 前缀 override
        legacy_key = "profile:" + key[len("added:"):]
        cfg.set_override(legacy_key, KEYBOARD, "旧版改名")
        scanner = Scanner(cfg)
        dev = Device(key=key, name="Demo Mouse", kind=MOUSE, level=80)
        scanner._apply_prefs([dev])
        self.assertEqual(dev.name, "旧版改名")
        self.assertEqual(dev.kind, KEYBOARD)

        # clear_override 同时清理新旧前缀
        cfg.clear_override(key)
        self.assertEqual(cfg.override_for(key), {})
        self.assertEqual(cfg.override_for(legacy_key), {})

    def test_oem_and_profiles_open_blocking(self) -> None:
        calls: list[bool] = []

        class FakeDev:
            def open_path(self, _path):
                pass

            def set_nonblocking(self, flag):
                calls.append(bool(flag))

        fake_hid = types.SimpleNamespace(device=FakeDev)
        with mock.patch.object(oem, "hid", fake_hid), mock.patch.object(profiles, "hid", fake_hid):
            oem._open(b"fake")
            profiles._open(b"fake")
        self.assertEqual(calls, [False, False])

    def test_hid_desc_4byte_extended_usage(self) -> None:
        # 4 字节扩展 Usage：高 16 位为 Page (0x0006)，低 16 位为 Usage ID (0x0020)
        desc = bytes([
            0x0B, 0x20, 0x00, 0x06, 0x00,  # Usage (4-byte): 0x00060020
            0x75, 0x08,                    # Report Size (8)
            0x95, 0x01,                    # Report Count (1)
            0x25, 0x64,                    # Logical Maximum (100)
            0x81, 0x02,                    # Input (Data, Var, Abs)
        ])
        fields = hid_desc.parse_battery_fields(desc)
        self.assertEqual(len(fields), 1)
        self.assertEqual(fields[0]["bit_size"], 8)
        self.assertEqual(fields[0]["logical_max"], 100)

    def test_trayplace_dpi_and_multilang_chevron(self) -> None:
        class FakePoint:
            def __init__(self, x, y):
                self._x, self._y = x, y

            def x(self):
                return self._x

            def y(self):
                return self._y

        class FakeGeo:
            def topLeft(self):
                return FakePoint(1920, 0)

        class FakeScreen:
            def devicePixelRatio(self):
                return 1.5

            def geometry(self):
                return FakeGeo()

        class FakeApp:
            def screenAt(self, _pt):
                return FakeScreen()

            def primaryScreen(self):
                return FakeScreen()

        with mock.patch("PySide6.QtGui.QGuiApplication.instance", return_value=FakeApp()):
            px, py = trayplace._to_physical(2020, 100)
        # 1920 + (2020 - 1920) * 1.5 = 2070, not 2020 * 1.5 = 3030
        self.assertEqual((px, py), (2070, 150))

        self.assertTrue(trayplace.is_overflow_chevron_name("显示隐藏的图标"))
        self.assertTrue(trayplace.is_overflow_chevron_name("顯示隱藏的圖示"))
        self.assertTrue(trayplace.is_overflow_chevron_name("Show hidden icons"))
        self.assertTrue(trayplace.is_overflow_chevron_name("隠れているインジケーターを表示します"))
        self.assertTrue(trayplace.is_overflow_chevron_name("숨겨진 아이콘 표시"))
        self.assertFalse(trayplace.is_overflow_chevron_name("外设电量 80%"))

    def test_hidlist_shared_thread_isolated(self) -> None:
        results: dict[str, tuple[list[dict], bool]] = {}

        def worker(name: str, vid: int, delay: float):
            with mock.patch.object(hidlist, "_load", return_value=[{"vendor_id": vid, "product_id": 1}]):
                with hidlist.shared():
                    hidlist.claim(vid, 1, "7&aaa&0&0000")
                    time.sleep(delay)
                    results[name] = (hidlist.devices(), hidlist.taken(vid, 1, "7&aaa&0&0000"))

        t1 = threading.Thread(target=worker, args=("t1", 0x1111, 0.08))
        t2 = threading.Thread(target=worker, args=("t2", 0x2222, 0.02))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        self.assertEqual(results["t1"][0][0]["vendor_id"], 0x1111)
        self.assertTrue(results["t1"][1])
        self.assertEqual(results["t2"][0][0]["vendor_id"], 0x2222)
        self.assertTrue(results["t2"][1])

    def test_tray_theme_modes(self) -> None:
        theme.set_tray_mode("dark")
        self.assertEqual(theme.tray_icon_color(), theme.TRAY_INK)
        self.assertEqual(theme.tray_charge_color(), theme.TRAY_CHARGE)

        theme.set_tray_mode("light")
        self.assertEqual(theme.tray_icon_color(), theme.TRAY_INK_LIGHT)
        self.assertEqual(theme.tray_charge_color(), theme.TRAY_CHARGE_LIGHT)

        theme.set_tray_mode("auto")
        with mock.patch.object(theme, "_system_taskbar_is_light", return_value=False):
            self.assertEqual(theme.tray_icon_color(), theme.TRAY_INK_LIGHT)
        with mock.patch.object(theme, "_system_taskbar_is_light", return_value=True):
            self.assertEqual(theme.tray_icon_color(), theme.TRAY_INK)

    def test_external_profile_list_and_delete(self) -> None:
        folder = profiles.external_dir()
        sample = folder / "my-device.json"
        sample.write_text(json.dumps({
            "id": "my-device",
            "label": "My Device",
            "vendor": "Test",
            "known_ids": [{"vid": "1234", "pid": "5678"}],
        }), encoding="utf-8")

        items = profiles.list_external()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], "my-device")
        self.assertEqual(items[0]["vid_pid"], "1234:5678")

        # 路径穿越必须被拒绝
        self.assertFalse(profiles.delete_external("../evil"))
        self.assertTrue(sample.exists())

        self.assertTrue(profiles.delete_external("my-device"))
        self.assertFalse(sample.exists())

    def test_config_corrupt_json_fallback(self) -> None:
        cfg_file = config.config_path()
        cfg_file.parent.mkdir(parents=True, exist_ok=True)
        cfg_file.write_text("{broken json", encoding="utf-8")
        cfg = config.Config()
        self.assertEqual(cfg.get("theme"), "dark")
        self.assertEqual(cfg.get("tray_theme"), "auto")

    def test_make_shortcut_single_quote_path(self) -> None:
        if sys.platform != "win32":
            self.skipTest("Windows only")
        base = Path(self._tmp.name) / "O'Connor Dir"
        target = base / "dummy.exe"
        link = base / "My App.lnk"
        base.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"exe")
        ok = uninstall_helper.make_shortcut(link, target, base)
        self.assertTrue(ok)
        self.assertTrue(link.exists())

    def test_builtin_profiles_all_valid(self) -> None:
        import profiles_data

        self.assertGreater(len(profiles_data.BUILTIN), 0)
        for pid, raw in profiles_data.BUILTIN.items():
            item = profiles.normalize(raw, "builtin", pid)
            self.assertIsNotNone(item, f"内置协议归一化失败: {pid}")


if __name__ == "__main__":
    unittest.main()
