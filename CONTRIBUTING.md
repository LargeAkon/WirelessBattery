# 参与贡献

感谢你对 WirelessBattery 的关注与贡献！

## 本地开发

需要 Python 3.10+ 与 Windows 10 / 11：

```bash
python -m pip install -r requirements.txt
cd app && python main.py
```

## 运行测试

```bash
python tools/test_protocols.py
python tools/test_packs.py
python tools/test_reveal.py
python tools/test_install.py
python -m unittest discover -s tests -v
python tools/smoke.py
```

## 开发约定

- **不引入 `hashlib` / `random`**：打包时已剔除 OpenSSL 以控制安装包体积。
- **卡片内不运行时 `setStyleSheet()`**：`CardWindow` 为无边框透明窗口，运行时重刷样式会导致子控件异常变成独立原生窗口。
- **导入以 `app/` 为根**：如 `from version import APP_VERSION`，保持与 `cd app && python main.py` 及 PyInstaller 一致。
- **新增设备协议**：优先放在 `app/providers/packs/` 对应类型目录中，说明见 [`app/providers/packs/README.md`](app/providers/packs/README.md)。
