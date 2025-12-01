# 抓包脚本与插件使用说明

本文档介绍 `scripts/mitm_capture.py` 与 `collector/mitm_saver.py` 的类型、函数 API 和调用方式。

## 目标与原理
- 基于 mitmproxy 的 `mitmdump` 进程，监听本地 `8080` 端口，设置上游代理为 `http://127.0.0.1:7890`。
- 自动尝试启动 Chromium 系浏览器并设置代理，打开目标 URL 后开始抓包。
- 数据保存：
  - 归档文件：`flows.mitm`（mitmproxy 原生 flow 文件）。
  - 逐条拆分：请求/响应元数据与正文、WebSocket 消息分别保存为独立文件。

## 目录结构
- 数据根目录（默认 `/data`，若不可写回退到 `./data`）：
  - `<DATA_DIR>/<YYYYMMDD>/<YYYYMMDD_HHMMSS>/` 即一次会话目录。

## 脚本：scripts/mitm_capture.py:1
- `ensure_data_dir(preferred: Path|None) -> Path`
  - 选择可写的数据根目录：参数 > 环境变量 `DATA_DIR` > `./data`。
- `build_session_dir(data_root: Path) -> Path`
  - 创建会话目录（以启动时间命名）。
- `find_browser_cmd() -> list[str] | None`
  - 发现可用浏览器命令（chrome/chromium/brave）。
- `launch_browser(url: str, proxy: str) -> subprocess.Popen | None`
  - 使用 `--proxy-server` 参数启动浏览器并访问 URL；找不到则回退到 `xdg-open`。
- `start_mitmdump(session_dir: Path, listen_port: int, upstream: str) -> subprocess.Popen`
  - 启动 `mitmdump`，设置：`--mode upstream:<upstream>`、`-p <port>`、`-w flows.mitm`、`-s collector/mitm_saver.py`。
- `main(argv: list[str]|None) -> int`
  - 组合以上流程；捕获 Ctrl+C 优雅退出。

运行示例：
```
python scripts/mitm_capture.py \
  --url https://www.bilibili.com/blackboard/garb/game.html?f_source=zhibo&from=pclive \
  --port 8080 \
  --upstream http://127.0.0.1:7890 \
  --data-dir /data
```

## 插件：collector/mitm_saver.py:1
- 环境变量：`MITM_SAVE_DIR`（由控制脚本设置为会话目录）。
- 类：`PacketSaver`
  - `request(flow)`：保存请求元数据与正文（按 Content-Type 猜扩展名）。
  - `response(flow)`：保存响应元数据与正文。
  - `websocket_start(flow)` / `websocket_end(flow)`：记录 WS 开/关事件。
  - `websocket_message(flow)`：保存 WS 消息（文本 `.txt` / 二进制 `.bin`），方向 `c2s/s2c`。

## 先决条件与注意事项
- 需安装：`mitmproxy`、Chromium 系浏览器或能设置系统代理的浏览器。
- 首次使用需在被代理浏览器访问 `http://mitm.it` 安装根证书。
- 请遵守目标网站 ToS；避免提交任何敏感信息至仓库。

