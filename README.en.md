<div align="center">

<h1>WirelessBattery</h1>

<p>A Windows tray utility that shows the battery of <b>2.4G wireless keyboards, mice, gamepads, and headsets</b> on one screen.</p>

<p><b>2.4G only. Bluetooth is not read.</b></p>

<p>
<a href="README.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-0A0B0C?style=for-the-badge" alt="中文"></a>
</p>

<p>
<img src="https://img.shields.io/badge/Windows-10%20%2F%2011-0078D4?style=flat-square&logo=windows11&logoColor=white" alt="Windows">
<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square" alt="License">
<img src="https://img.shields.io/github/v/release/LargeAkon/WirelessBattery?style=flat-square&label=release&color=0A0B0C" alt="release">
<img src="https://img.shields.io/github/downloads/LargeAkon/WirelessBattery/total?style=flat-square&label=downloads" alt="downloads">
</p>

<p>
<a href="https://github.com/LargeAkon/WirelessBattery/releases/latest"><img src="https://img.shields.io/badge/Download-WirelessBatterySetup.exe-2ea44f?style=for-the-badge&logo=windows&logoColor=white" alt="Download"></a>
</p>

<p>
<a href="#interface">Interface</a> ·
<a href="#supported-devices">Supported devices</a> ·
<a href="#install">Install</a> ·
<a href="#usage">Usage</a> ·
<a href="#adding-a-device">Adding a device</a>
</p>

</div>

---

## Interface

<div align="center">
  <img src="docs/tray.png" width="760" alt="Tray icon at each battery level">
  <br><sub>The filled length of the battery is the charge left. While charging, green fills from the current level to full.</sub>
</div>

<div align="center">
  <img src="docs/card-light.png" width="380" alt="Device card, light theme">
  <img src="docs/card.png" width="380" alt="Device card, dark theme">
  <br><sub>Left-click the tray icon. Every online device is on one screen.</sub>
</div>

---

## Features

| | |
|---|---|
| **Tray reading** | The icon fill follows the level. While charging, green grows from the current level to full. |
| **Hover** | Resting on the icon opens the card. A click pins it. Turn it off in Settings. It stays closed in fullscreen, and on the taskbar overflow chevron. |
| **Several devices** | Keyboards, mice, gamepads, and headsets share one list. Charging shows a bolt. |
| **Sleep** | A missed read keeps the last level until the keep window ends. |
| **Refresh** | Every 10, 15, or 20 minutes. Charging switches to 30 seconds. |
| **Find / add** | Find runs every channel. Add picks a model, tries a read, then polls it later. |
| **Start with Windows** | Writes HKCU. No administrator rights. |

If a reply is not an exact percentage, the device is left off the list. There is no `--` and no guessed number.

---

## Supported devices

USB 2.4G receivers only. A few models also answer over a cable. Bluetooth, laptop batteries, and phones are not read.

| Channel | Coverage |
|---|---|
| **HID++ 2.0** | Logitech |
| **Evision** | ATK, VGN, VXE, WOBKEY (`320F`). The Rainy75 product name is Wireless Gaming Keyboard: query only while no key is held, stop at once on a keypress, ignore mouse movement, and follow the refresh interval in Settings |
| **Compx** | Page `FF02`: ATK, VXE, VGN mice, Dareu, Pulsar, AULA keyboards, and similar |
| **Nordic 54** | ATK Zero and similar (`373B`) |
| **0x83** | WLmouse, Lamzu, G-Wolves, MCHOSE, and some Sinowealth reference designs |
| **Razer / ASUS / VAXEE** | Razer, ROG / TUF, VAXEE |
| **Angry Miao / Ajazz / Akko** | Status report on `3151` |
| **SteelSeries / Flydigi / HyperX** | Arctis, Aerox, Rival 3; Flydigi Vader 5 Pro; HyperX 2.4G headsets |
| **Rapoo / JBL / 8BitDo / Sony** | The device reports on its own. DualSense is not read |
| **Packs** | The models below. A hit needs the interface and a valid reply |
| **XInput** | Xbox controllers on 2.4G. Shows empty / low / medium / full, not a percentage. Wired and Bluetooth are not read |

**Profile library**

| Brand | Models |
|---|---|
| VXE | V3 NK / R1 Nearlink, R1 Pro Max / R1 SE |
| ATK | F1 family, A9 Air, Z87 / A87 Pro / V75X, N9V2 headset, Nordic 54 mice |
| VGN | Beiying, Dragonfly, F1 / F2, V98 Pro, ryMs receivers |
| MCHOSE | G75 / Z75S / K99 / GX87, A7, V9, G7 |
| Lingbao / AULA / LEOBOG | K98, M1 Pro, M5PRO Max, F99 Pro, F108 Pro, Hi75c Pro, HI98PRO |
| ASUS ROG / HyperX | AZOTH, HARPE, KERIS, SPEEDNOVA, PELTA / DELTA II; Cloud II / III, Alpha |
| Other | Dareu, Siberia, Pulsar, Scyrox, Hitscan, CHERRY, MOONDROP, GANSS, SHADOW, EWEADN, Delux, BETOP, VAXEE, HECATE, Titanium |

**Protocol packs**

| Brand | Model | VID:PID |
|---|---|---|
| PULSAR | X2 V2 | `3554:F508` |
| CHERRY | PIXIU75 | `046A:01E4` / `01E2` |
| ASUS ROG | Strix Scope II 96, wireless headset | `0B05:1ACE` / `1AFA` |
| INPHIC / DELUX | ZHEN, M900 Pro | `1D57:FA65` |
| HECATE | G5M Pro | `35BB:D00B` |
| GameSir | G7 Pro CE | `3537:*` |
| AJAZZ | AK870 | `3151:4011` |
| LINGBAO | M5PRO Max, K98 | `3151:402D` / `3554:FA09` |
| THUNDEROBOT | ML903 NearLink Se | `369B:0234` |
| EWEADN | X87, S9 | `0C45:FEFE` / `372E:1026` |
| RAPOO | VT3 gen 2 | `24AE:*` |
| MOJHON | GALE2 | `E2B7:122C` |
| AKG | N9 Hybrid | `0ECB:20D9` |
| SHADOW | SHADOW | `3654:6901` |
| GANSS / AULA | GS3104T-Pro / F108 Pro | `05AC:024F` |
| BETOP | T9 / Kunpeng 20 | `20BC` / `20DD` |
| AULA | F99 Pro, G9, L9 Ultra, HERO 68 Air | `3554:FA09` / `38A6` / `372E:106C` |
| VGN | Dragonfly F1 / F2, Y2, V98 Pro | `391D` / `3554:FB56` / `320F` |
| ATK / VXE | Wireless mice / A98 Pro | `373B:*` |
| RAZER | Viper V4 Pro, V3 Pro SE, BlackShark V2 Pro, Kraken V4 | `1532` |
| MCHOSE | G87, K99, X75, K7, G3, A5, V9 / X9, G75 Pro, QHW | `3837` / `41E4` / `3554:FA09` |
| SONY / Haute42 | INZONE H9 II, Adapter 4DS | `054C:0FA8` / `0CE6` |
| HyperX | Cloud Flight 2 | `03F0:0AC1` |

Packs are split by mouse / keyboard / headset / gamepad, one file per brand. To add a device, see [`app/providers/packs/README.md`](app/providers/packs/README.md).

**Not read:** Bluetooth devices, system batteries, receivers with no battery field, Nintendo controllers, Lofree / IPI / EPOS. Other models can try Add device on the diagnosis page.

---

## Install

Download `WirelessBatterySetup.exe` from [Releases](https://github.com/LargeAkon/WirelessBattery/releases/latest). About 42 MB, runtime included, Python not required. Choose a folder, shortcuts, and start with Windows. An uninstaller is included.

From source:

```bash
git clone https://github.com/LargeAkon/WirelessBattery.git
cd WirelessBattery
python -m pip install -r requirements.txt
cd app && python main.py
```

Python 3.10+ and Windows 10 / 11. Build with `python build.py`. The installer is `dist/WirelessBatterySetup.exe`.

---

## Usage

Rest the pointer on the tray icon to open the card. <kbd>Left click</kbd> pins or closes it. <kbd>Right click</kbd> opens the menu.

The first launch runs a full lookup. Later refreshes only read devices already recognized. If the list is empty, use **自动查找设备** under it.

| Menu | What it does |
|---|---|
| 立即刷新 | Re-read devices already recognized |
| 打开设置 | Interval, theme, tray icon tone (auto / dark / light), acrylic, hover, start with Windows |
| 设备诊断 | Find devices, add one, manage added profiles, export a report |
| 退出 | Quit |

Click a device on the card to change its type or display name, or reset to default. Currently the application UI is in Simplified Chinese.

---

## Adding a device

1. Right-click the tray, then **设备诊断**, then **自动查找设备**. Try more than once.
2. If it is still missing, use **添加设备**, pick the receiver and model, then **试读**.
3. If the model is unknown, use **自动探测**.
4. If that fails, **导出报告** and attach the desktop txt to [Issues](https://github.com/LargeAkon/WirelessBattery/issues).

You can also download the source and hand the report to an AI to add the device in the same pack layout.

No network, no update check, no telemetry. Settings stay in `%APPDATA%\WirelessBattery\config.json`, logs in `%APPDATA%\WirelessBattery\logs\app.log`. A report is written to the desktop only when you export it.

---

## License

[MIT](LICENSE) © 2026 Akon
