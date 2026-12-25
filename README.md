<div align="center">

<h1>外设电量 · WirelessBattery</h1>

<p>Windows 托盘小工具：一屏看完 <b>2.4G 无线键盘、鼠标、手柄、耳机</b> 的电量。</p>

<p><b>只读 2.4G 无线设备，不读蓝牙。</b></p>

<p>
<a href="README.en.md"><img src="https://img.shields.io/badge/English-0A0B0C?style=for-the-badge" alt="English"></a>
</p>

<p>
<img src="https://img.shields.io/badge/Windows-10%20%2F%2011-0078D4?style=flat-square&logo=windows11&logoColor=white" alt="Windows">
<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square" alt="License">
<img src="https://img.shields.io/github/v/release/LargeAkon/WirelessBattery?style=flat-square&label=release&color=0A0B0C" alt="release">
<img src="https://img.shields.io/github/downloads/LargeAkon/WirelessBattery/total?style=flat-square&label=downloads" alt="downloads">
</p>

<p>
<a href="https://github.com/LargeAkon/WirelessBattery/releases/latest"><img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-WirelessBatterySetup.exe-2ea44f?style=for-the-badge&logo=windows&logoColor=white" alt="Download"></a>
</p>

<p>
<a href="#界面">界面</a> ·
<a href="#支持设备">支持设备</a> ·
<a href="#安装">安装</a> ·
<a href="#使用">使用</a> ·
<a href="#适配新设备">适配新设备</a>
</p>

</div>

---

## 界面

<div align="center">
  <img src="docs/tray.png" width="760" alt="托盘图标各电量档位">
  <br><sub>托盘图标：电池内腔填多长，就是还剩多少电；充电时绿色从当前电量涨到满</sub>
</div>

<div align="center">
  <img src="docs/card-light.png" width="380" alt="设备卡片 · 浅色主题">
  <img src="docs/card.png" width="380" alt="设备卡片 · 深色主题">
  <br><sub>设备卡片：左键点托盘图标弹出，所有在线设备一屏看完</sub>
</div>

---

## 功能

| 能力 | 说明 |
|---|---|
| **托盘读数** | 图标填充跟着电量走；充电时绿色从当前电量涨满 |
| **悬停即看** | 停在图标上就弹卡片，点开才钉住。设置里可关。全屏时不弹，停在任务栏「^」上也不弹 |
| **多设备同屏** | 键鼠、手柄、耳机同时列出，充电时名字旁带闪电 |
| **休眠不丢** | 读不到时沿用上次读数，过保留时长再移除 |
| **刷新** | 10 / 15 / 20 分钟；充电中改为 30 秒 |
| **自动查找 / 手动添加** | 查找跑完全部通道；添加时选型号试读，通过后随刷新读取 |
| **开机自启** | 写 HKCU，无需管理员 |

读不出确切百分比就不列出，不显示 `--`，也不猜一个数。

---

## 支持设备

只读插在 USB 上的 2.4G 接收器，少数型号插线也能读。蓝牙、笔记本电池、手机不读。

| 通道 | 覆盖 |
|---|---|
| **HID++ 2.0** | 罗技全系 |
| **Evision** | ATK、VGN、VXE、WOBKEY（`320F`）。Rainy75 的产品名是 Wireless Gaming Keyboard：键盘松开才问，一按键立刻停，鼠标移动不打断，下一次跟设置里的刷新间隔走 |
| **Compx** | 页面 `FF02` 的接收器：ATK、VXE、VGN 鼠标、达尔优、Pulsar、狼蛛键盘等 |
| **Nordic 54** | ATK Zero 一类（`373B`） |
| **0x83** | 万灵花兽、兰族、G-Wolves、迈从，以及中颖公版上的部分狼蛛、前行者、黑爵、多彩 |
| **Razer / ASUS / VAXEE** | 雷蛇、华硕 ROG / TUF、VAXEE |
| **怒喵 / 黑爵 / Akko** | `3151` 状态报告 |
| **赛睿 / 飞智 / HyperX** | Arctis、Aerox、Rival 3；飞智 Vader 5 Pro；HyperX 2.4G 耳机 |
| **雷柏 / JBL / 八位堂 / 索尼** | 设备自己上报，程序只听。DualSense 不做 |
| **协议包** | 下表这些型号，按接口和回包校验判定 |
| **XInput** | Xbox 手柄的 2.4G。只显示空 / 低 / 中 / 满，不显示百分比。有线和蓝牙不读 |

**协议库**

| 品牌 | 型号 |
|---|---|
| VXE | V3 NK / R1 Nearlink、R1 Pro Max / R1 SE |
| ATK | F1 系、A9 Air、Z87 / A87 Pro / V75X、N9V2 耳机、Nordic 54 鼠标 |
| VGN | 北影、蜻蜓、F1 / F2 系、V98 Pro、ryMs 接收器 |
| 迈丛 MCHOSE | G75 / Z75S / K99 / GX87、A7、V9、G7 |
| 凌豹 / 狼蛛 / LEOBOG | K98、M1 Pro、M5PRO Max、F99 Pro、F108 Pro、Hi75c Pro、HI98PRO |
| 华硕 ROG / HyperX | AZOTH、HARPE、KERIS、SPEEDNOVA、PELTA / DELTA II；Cloud II / III、Alpha |
| 其他 | 达尔优、西伯利亚、Pulsar、Scyrox、Hitscan、CHERRY、水月雨、高斯、寸渊影弑、前行者、多彩、北通、VAXEE、HECATE、钛度 |

**协议包**

| 品牌 | 型号 | VID:PID |
|---|---|---|
| 派世 PULSAR | X2 V2 | `3554:F508` |
| CHERRY | PIXIU75 | `046A:01E4` / `01E2` |
| 华硕 ROG | Strix Scope II 96、无线耳机 | `0B05:1ACE` / `1AFA` |
| 英菲克 / DELUX | ZHEN、M900 Pro | `1D57:FA65` |
| HECATE | G5M Pro | `35BB:D00B` |
| 盖世小鸡 | G7 Pro CE | `3537:*` |
| 黑爵 AJAZZ | AK870 | `3151:4011` |
| 凌豹 LINGBAO | M5PRO Max、K98 | `3151:402D` / `3554:FA09` |
| 雷神 | ML903 NearLink Se | `369B:0234` |
| 前行者 | X87、S9 | `0C45:FEFE` / `372E:1026` |
| 雷柏 | VT3 二代 | `24AE:*` |
| 墨将 | 烈风 2 | `E2B7:122C` |
| AKG | N9 Hybrid | `0ECB:20D9` |
| 寸渊影弑 | SHADOW | `3654:6901` |
| GANSS / 狼蛛 | GS3104T-Pro / F108 Pro | `05AC:024F` |
| 北通 | T9 / 鲲鹏 20 | `20BC` / `20DD` |
| 狼蛛 AULA | F99 Pro、G9、L9 Ultra、HERO 68 Air | `3554:FA09` / `38A6` / `372E:106C` |
| VGN | 蜻蜓 F1 / F2、Y2、V98 Pro | `391D` / `3554:FB56` / `320F` |
| ATK / VXE | 无线鼠标 / A98 Pro | `373B:*` |
| 雷蛇 | 毒蝰 V4 Pro、V3 Pro SE、BlackShark V2 Pro、Kraken V4 | `1532` |
| 迈从 | G87、K99、X75、K7、G3、A5、V9 / X9、G75 Pro、QHW | `3837` / `41E4` / `3554:FA09` |
| 索尼 / Haute42 | INZONE H9 II、Adapter 4DS | `054C:0FA8` / `0CE6` |
| HyperX | Cloud Flight 2 | `03F0:0AC1` |

协议按鼠标 / 键盘 / 耳机 / 手柄分目录，一个品牌一个文件。加设备看 [`app/providers/packs/README.md`](app/providers/packs/README.md)。

**暂不支持：** 蓝牙设备、系统电池、没有电量字段的公版接收器、任天堂手柄、Lofree / IPI / EPOS。其余型号可以在诊断页试「添加设备」。

---

## 安装

到 [Releases](https://github.com/LargeAkon/WirelessBattery/releases/latest) 下载 `WirelessBatterySetup.exe`，双击安装。约 42 MB，自带运行库，不用装 Python。可选路径、快捷方式和开机自启，自带卸载。

从源码运行：

```bash
git clone https://github.com/LargeAkon/WirelessBattery.git
cd WirelessBattery
python -m pip install -r requirements.txt
cd app && python main.py
```

需要 Python 3.10+ 与 Windows 10 / 11。打包：`python build.py`，产物是 `dist/WirelessBatterySetup.exe`。

---

## 使用

鼠标停在托盘图标上弹出卡片。<kbd>左键</kbd> 钉住或收起，<kbd>右键</kbd> 打开菜单。

第一次启动会自动完整查找。之后的刷新只读已经认得的设备。列表空着时，点下方「自动查找设备」再找一次。

| 菜单 | 作用 |
|---|---|
| 立即刷新 | 重读已经识别到的设备 |
| 打开设置 | 间隔、外观、托盘图标配色（自动/深色/浅色）、毛玻璃、悬停弹窗、自启动 |
| 设备诊断 | 自动查找、添加设备、已添加管理、导出报告 |
| 退出 | 完全退出 |

卡片上点击设备可以修改显示名和设备类型，也可以恢复默认。

---

## 适配新设备

1. 右键托盘 → **设备诊断** → **自动查找设备**（可多试几次）
2. 还没有，点 **添加设备**，选接收器和型号，再点 **试读**
3. 不知道型号就点 **自动探测**
4. 仍不行就 **导出报告**，把桌面上的 txt 发到 [Issues](https://github.com/LargeAkon/WirelessBattery/issues)

也可以下载源码，把报告交给 AI 按现有协议包的写法补一台设备。

不联网，没有更新检查和统计。配置在 `%APPDATA%\WirelessBattery\config.json`，运行日志在 `%APPDATA%\WirelessBattery\logs\app.log`。诊断报告只在你点导出时写到桌面。

---

## License

[MIT](LICENSE) © 2026 Akon
