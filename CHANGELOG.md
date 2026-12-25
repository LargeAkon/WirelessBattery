# Changelog

## v1.5.48 (2026-12-25)

### Fixed
- 修复 `CardWindow.showEvent` 重复定义导致窗口位置防漂移巡检（`_anchor_watch`）未启动的问题。
- 修复 `autodiag.remember()` 生成 `profile:` key 前缀与 `providers/added.py` 的 `added:` 不一致导致改名/改类型失效的问题，并向后兼容旧版 `profile:` override。
- 修复 `oem.py` 与 `profiles.py` 非阻塞模式下循环读 HID 造成的单核 CPU 忙等（改为阻塞读 + 超时）。
- 修复 `hid_desc.py` 4 字节扩展 Usage 高低 16 位解析颠倒的问题。
- 修复 `trayplace.py` 多屏异倍缩放下 UIA 物理像素坐标换算错误，补充多语言与 `AutomationId` 溢出箭头识别及退出时 COM 指针释放。
- 修复 `tools/test_install.py` 仍引用旧版 `payload.zip` 导致无法运行的问题。

### Added
- 新增托盘图标配色模式设置（自动跟随 Windows 任务栏 / 深色 / 浅色），并监听系统主题切换自动更新托盘图标。
- 新增点击卡片设备行编辑显示名与设备类型（或恢复默认）的弹窗（`DeviceEditDialog`）。
- 新增诊断页「已添加管理」弹窗（`ExternalProfilesDialog`），支持查看和删除用户外置协议。
- 新增统一版本源 `app/version.py`、轻量轮转日志 `app/applog.py`、共享卸载与安全快捷方式工具 `app/uninstall_helper.py`。
- 新增 `tests/test_core.py`、`pyproject.toml`、`.github/workflows/ci.yml` 与 `CONTRIBUTING.md`。

### Changed
- `hidlist.shared()` 改为线程局部状态并新增全局可重入扫描锁 `hidlist.scan_lock()`；`Scanner._cache` 加锁并支持协作式停止。
- `AddDeviceWindow.reload()` 改为后台线程异步枚举接收器，避免打开弹窗时阻塞界面。
- `evision.py` 增加关闭事件 `request_stop()`，退出程序时不再卡在 Rainy75 慢等待。
- 卸载入口改为直接调用 `WirelessBattery.exe --uninstall`，移除安装目录中冗余的 42 MB 独立 `uninstall.exe`，并支持可选清理用户配置。
- 单实例命名管道按当前用户隔离，避免多用户环境冲突。
- 抽离 `app/ui/card_win32.py`，收敛重复的 HID 路径/命名工具到 `app/providers/hidpath.py`。
- `build.py` 动态查找本地 Python 3.x 解释器，不再硬编码 `Python312`。
