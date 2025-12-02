#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 mitmproxy 监听 8080 端口并通过上游代理转发到 127.0.0.1:7890，
同时自动尝试启动浏览器访问目标页面，启动后即可抓包。

功能说明：
1. 创建数据保存目录：默认基于环境变量 DATA_DIR（默认 /data；若不可写则回退到 ./data）。
   目录结构为：<DATA_DIR>/<YYYYMMDD>/<YYYYMMDD_HHMMSS>/
2. 启动 mitmdump，写入流量归档 flows.mitm，并加载自定义插件保存请求/响应/WS 消息到上述目录。
3. 尝试启动 Chromium/Chrome/Brave 浏览器，并设置代理为 http://127.0.0.1:8080 打开目标 URL。

使用方式：
  python scripts/mitm_capture.py \
    --url https://www.bilibili.com/blackboard/garb/game.html?f_source=zhibo&from=pclive \
    --port 8080 \
    --upstream http://127.0.0.1:7890 \
    --data-dir /data

注意：
- 首次使用需在被代理的浏览器中安装 mitmproxy CA 证书（访问 http://mitm.it 按提示安装）。
- 本脚本依赖外部命令 `mitmdump` 以及可用的浏览器（如 google-chrome/chromium/brave-browser）。
- 若未检测到浏览器，将回退为 `xdg-open` 打开 URL（此时需手动设置系统代理为 127.0.0.1:8080）。
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import signal
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def is_writable(path: Path) -> bool:
    """判断给定路径是否具备可写权限。"""
    try:
        path.mkdir(parents=True, exist_ok=True)
        test_file = path / ".perm_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink(missing_ok=True)
        return True
    except Exception:
        return False


def ensure_data_dir(preferred: Path | None = None) -> Path:
    """确保数据根目录存在并可写。

    优先顺序：
    1. 参数传入路径（--data-dir）
    2. 环境变量 DATA_DIR（默认 /data）
    3. 工作目录下的 ./data
    """
    candidates = []
    if preferred:
        candidates.append(preferred)
    env_dir = os.environ.get("DATA_DIR", "/data")
    candidates.append(Path(env_dir))
    candidates.append(Path("./data"))

    for c in candidates:
        if is_writable(c):
            return c.resolve()
    # 若都不可写，则抛出异常
    raise RuntimeError("无法创建可写的数据目录，请检查权限或指定 --data-dir。")


def build_session_dir(data_root: Path) -> Path:
    """基于当前日期与启动时间构建会话目录。

    目录层级：<DATA_DIR>/<YYYYMMDD>/<YYYYMMDD_HHMMSS>/
    """
    now = datetime.now()
    date_str = now.strftime("%Y%m%d")
    start_str = now.strftime("%Y%m%d_%H%M%S")
    session_dir = data_root / date_str / start_str
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def _windows_common_paths() -> list[Path]:
    """返回常见 Windows 浏览器安装路径列表。"""
    roots = [
        Path(os.environ.get("ProgramFiles", r"C:\\Program Files")),
        Path(os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")),
    ]
    paths: list[Path] = []
    for root in roots:
        paths.extend(
            [
                root / "Google" / "Chrome" / "Application" / "chrome.exe",
                root / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                root / "BraveSoftware" / "Brave-Browser" / "Application" / "brave.exe",
                root / "Chromium" / "Application" / "chromium.exe",
            ]
        )
    return paths


def find_browser_cmd() -> list[str] | None:
    """尝试发现可用的 Chromium 系浏览器启动命令（跨平台）。"""
    system = platform.system().lower()
    if system == "windows":
        # 先尝试 PATH 中的命令
        candidates = ["chrome", "msedge", "brave", "chromium"]
        for c in candidates:
            exe = shutil.which(c)
            if exe:
                return [exe]
        # 再尝试常见安装路径
        for p in _windows_common_paths():
            if p.exists():
                return [str(p)]
        return None
    else:
        candidates = [
            "google-chrome",
            "chromium-browser",
            "chromium",
            "brave-browser",
            "msedge",
        ]
        for c in candidates:
            if shutil.which(c):
                return [c]
        return None


def launch_browser(url: str, proxy: str, prefer_system: bool = False) -> subprocess.Popen | None:
    """尝试以指定代理启动浏览器访问 URL。

    参数：
    - url: 目标地址
    - proxy: 代理地址，如 "http://127.0.0.1:8080"
    - prefer_system: 若为 True，优先使用系统默认浏览器打开（无法自动注入代理参数）。
    返回：浏览器子进程（若成功）或 None（回退方式）。
    """
    system = platform.system().lower()

    if not prefer_system:
        cmd = find_browser_cmd()
        if cmd is not None:
            full_cmd = cmd + [
                f"--proxy-server={proxy}",
                "--proxy-bypass-list=<-loopback>",
                url,
            ]
            try:
                return subprocess.Popen(full_cmd)
            except Exception as e:
                print(f"[WARN] 启动浏览器失败，将尝试系统默认浏览器：{e}", file=sys.stderr)

    # 回退方案：系统默认浏览器（需手动设置系统代理或浏览器内代理扩展）
    try:
        if system == "windows":
            # Windows: 优先使用 os.startfile 打开默认浏览器，避免 URL 中的 & 被 cmd 解释
            try:
                os.startfile(url)  # type: ignore[attr-defined]
                return None
            except Exception:
                # 兜底：使用 start，并对 URL 进行显式引用
                quoted = f'"{url}"'
                return subprocess.Popen(["cmd", "/c", "start", "", quoted])
        elif system == "darwin":
            open_cmd = shutil.which("open")
            if open_cmd:
                return subprocess.Popen([open_cmd, url])
        else:
            xdg = shutil.which("xdg-open")
            if xdg:
                return subprocess.Popen([xdg, url])
    except Exception as e:
        print(f"[WARN] 打开默认浏览器失败：{e}", file=sys.stderr)
    print("[WARN] 未能自动打开浏览器，请手动打开并确保代理指向 127.0.0.1:8080。", file=sys.stderr)
    return None


def start_mitmdump(session_dir: Path, listen_port: int, upstream: str) -> subprocess.Popen:
    """启动 mitmdump 进程。

    - 将流量归档写入 <session_dir>/flows.mitm
    - 加载自定义插件 collector/mitm_saver.py 自动落盘 HTTP/WS 数据
    - 设置上游代理至 `upstream` 并监听 `listen_port`
    """
    flows_path = session_dir / "flows.mitm"
    saver_script = Path("collector/mitm_saver.py").resolve()
    if not saver_script.exists():
        raise FileNotFoundError("未找到插件脚本 collector/mitm_saver.py，请确认仓库完整性。")

    env = os.environ.copy()
    env["MITM_SAVE_DIR"] = str(session_dir)

    cmd = [
        "mitmdump",
        "--set",
        "connection_strategy=lazy",
        "--mode",
        f"upstream:{upstream}",
        "-p",
        str(listen_port),
        "-w",
        str(flows_path),
        "-s",
        str(saver_script),
    ]
    print("[INFO] 启动 mitmdump:", " ".join(cmd))
    return subprocess.Popen(cmd, env=env)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="通过 mitmproxy 监听浏览器并抓包")
    parser.add_argument(
        "--url",
        default="https://www.bilibili.com/blackboard/garb/game.html?f_source=zhibo&from=pclive",
        help="启动后打开的目标 URL",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="mitmproxy 本地监听端口（默认 8080）",
    )
    parser.add_argument(
        "--upstream",
        default="http://127.0.0.1:7890",
        help="上游代理地址（默认 http://127.0.0.1:7890）",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="数据根目录（默认优先 DATA_DIR 环境变量，否则 /data，最后回退 ./data）",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="仅启动代理与保存，不尝试自动打开浏览器",
    )
    parser.add_argument(
        "--browser",
        default="auto",
        choices=["auto", "system"],
        help="auto 尝试定位 Chrome/Edge/Brave 并注入代理；system 仅用默认浏览器打开 URL",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    preferred = Path(args.data_dir) if args.data_dir else None
    data_root = ensure_data_dir(preferred)
    session_dir = build_session_dir(data_root)
    print(f"[INFO] 数据保存目录：{session_dir}")

    mitm_proc = start_mitmdump(session_dir, args.port, args.upstream)

    browser_proc = None
    if not args.no_browser:
        prefer_system = args.browser == "system"
        browser_proc = launch_browser(args.url, f"http://127.0.0.1:{args.port}", prefer_system=prefer_system)

    # 等待 Ctrl+C 退出
    print("[INFO] 抓包进行中，按 Ctrl+C 停止并退出……")
    try:
        mitm_proc.wait()
    except KeyboardInterrupt:
        print("\n[INFO] 收到中断信号，正在清理进程……")
    finally:
        # 优雅关闭 mitmdump
        if mitm_proc.poll() is None:
            try:
                mitm_proc.send_signal(signal.SIGINT)
                mitm_proc.wait(timeout=5)
            except Exception:
                mitm_proc.kill()
        # 可选：关闭浏览器
        if browser_proc and browser_proc.poll() is None:
            try:
                browser_proc.terminate()
            except Exception:
                browser_proc.kill()
        print(f"[INFO] 已退出。抓包数据位于：{session_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
