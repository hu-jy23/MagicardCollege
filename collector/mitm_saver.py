#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mitmproxy 插件：将 HTTP 请求/响应与 WebSocket 消息落盘保存。

保存策略：
- 以环境变量 MITM_SAVE_DIR 指定保存目录（由控制脚本设置）。
- 为每个 flow 生成一个自增序号 seq；
  - 保存请求元数据为 {seq}_request_meta.json，正文为 {seq}_request_body.<ext>
  - 保存响应元数据为 {seq}_response_meta.json，正文为 {seq}_response_body.<ext>
- WebSocket：
  - 连接开始/结束分别记录到 ws_{seq}_start.json / ws_{seq}_end.json
  - 每条消息保存为 ws_{seq}_{k}_{dir}.txt（或 .bin），其中 dir 为 c2s/s2c。

注意：
- 该插件不做去重与脱敏，请在数据使用前自行处理敏感字段。
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
from pathlib import Path
from typing import Dict, Any

from mitmproxy import ctx, http


def _safe_filename(name: str) -> str:
    """将任意字符串转换为较安全的文件名片段。"""
    return re.sub(r"[^a-zA-Z0-9._-]", "_", name)[:128]


def _guess_ext(content_type: str | None, is_text_fallback: bool = False) -> str:
    """根据 Content-Type 猜测扩展名，不可靠时回落到 .txt/.bin。"""
    if not content_type:
        return ".txt" if is_text_fallback else ".bin"
    ctype = content_type.split(";")[0].strip().lower()
    # 常用类型优先映射
    common = {
        "application/json": ".json",
        "text/html": ".html",
        "text/plain": ".txt",
        "application/javascript": ".js",
        "text/css": ".css",
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/webp": ".webp",
        "image/svg+xml": ".svg",
        "image/x-icon": ".ico",
        "application/octet-stream": ".bin",
    }
    if ctype in common:
        return common[ctype]
    # 尝试使用 mimetypes
    ext = mimetypes.guess_extension(ctype)
    if ext:
        return ext
    # 默认回落
    if ctype.startswith("text/"):
        return ".txt"
    return ".bin"


class PacketSaver:
    """抓包保存器：响应 mitmproxy 事件并将数据写入磁盘。"""

    def __init__(self) -> None:
        save_dir = os.environ.get("MITM_SAVE_DIR")
        if not save_dir:
            raise RuntimeError("环境变量 MITM_SAVE_DIR 未设置，无法确定保存目录。")
        self.base = Path(save_dir)
        self.base.mkdir(parents=True, exist_ok=True)
        self.seq = 0
        ctx.log.info(f"保存目录: {self.base}")

    # =============== HTTP 相关 ===============
    def _get_or_assign_sid(self, flow: http.HTTPFlow) -> str:
        """为 flow 分配并返回稳定的序号 sid（保存在 flow.metadata 中）。"""
        meta = getattr(flow, "metadata", None)
        if meta is None:
            flow.metadata = {}
            meta = flow.metadata
        if "sid" not in meta:
            self.seq += 1
            meta["sid"] = f"{self.seq:07d}"
        return meta["sid"]

    def request(self, flow: http.HTTPFlow) -> None:
        flow_id = self._get_or_assign_sid(flow)
        req = flow.request

        # 元数据
        meta: Dict[str, Any] = {
            "type": "request",
            "id": flow_id,
            "method": req.method,
            "url": req.url,
            "http_version": req.http_version,
            "headers": dict(req.headers),
            "timestamp_start": getattr(req, "timestamp_start", None),
        }
        (self.base / f"{flow_id}_request_meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        # 正文
        body = req.raw_content or b""
        ctype = req.headers.get("content-type")
        ext = _guess_ext(ctype, is_text_fallback=True)
        (self.base / f"{flow_id}_request_body{ext}").write_bytes(body)

    def response(self, flow: http.HTTPFlow) -> None:
        flow_id = self._get_or_assign_sid(flow)
        resp = flow.response
        if not resp:
            return

        # 元数据
        meta: Dict[str, Any] = {
            "type": "response",
            "id": flow_id,
            "status_code": resp.status_code,
            "reason": resp.reason,
            "http_version": resp.http_version,
            "headers": dict(resp.headers),
            "timestamp_end": getattr(resp, "timestamp_end", None),
        }
        (self.base / f"{flow_id}_response_meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        # 正文
        body = resp.raw_content or b""
        ctype = resp.headers.get("content-type")
        ext = _guess_ext(ctype, is_text_fallback=False)
        (self.base / f"{flow_id}_response_body{ext}").write_bytes(body)

    # =============== WebSocket 相关 ===============
    def websocket_start(self, flow: http.HTTPFlow) -> None:
        fid = self._get_or_assign_sid(flow)
        info = {
            "type": "websocket_start",
            "id": fid,
            "url": flow.request.url,
            "headers": dict(flow.request.headers),
        }
        (self.base / f"ws_{fid}_start.json").write_text(
            json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def websocket_message(self, flow: http.HTTPFlow) -> None:
        # 兼容性：从 flow.websocket.messages 中取最后一条
        try:
            msg = flow.websocket.messages[-1]
        except Exception:  # pragma: no cover - 版本兼容兜底
            return

        direction = "c2s" if getattr(msg, "from_client", False) else "s2c"
        fid = self._get_or_assign_sid(flow)
        # 文本/二进制分别保存
        if getattr(msg, "is_text", False):
            (self.base / f"ws_{fid}_{direction}.txt").write_text(
                msg.text or "", encoding="utf-8", errors="replace"
            )
        else:
            (self.base / f"ws_{fid}_{direction}.bin").write_bytes(msg.content or b"")

    def websocket_end(self, flow: http.HTTPFlow) -> None:
        fid = self._get_or_assign_sid(flow)
        info = {
            "type": "websocket_end",
            "id": fid,
            "url": flow.request.url,
        }
        (self.base / f"ws_{fid}_end.json").write_text(
            json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8"
        )


addons = [PacketSaver()]
