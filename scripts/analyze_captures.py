#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
采集数据离线分析脚本：对一次会话目录下的抓包数据做聚合与归类，
输出摘要报告（JSON/Markdown），用于区分“对局相关”与“环境/噪声”流量。

使用示例：
  python scripts/analyze_captures.py \
    --session-dir D:\\data\\20251201\\20251201_182324 \
    --out D:\\data\\20251201\\20251201_182324\\analysis

输出：
  - report.json           聚合统计与分类结果（机器可读）
  - report.md             人类友好的分析摘要（便于快速浏览与筛选）
  - flows_index.csv       HTTP 流量索引（id/方法/主机/路径/分类/大小/解压结果）
  - json/                 解析成功的 JSON 样本
  - decompressed/         解压后的正文（txt/bin/json），支持 gzip/deflate/br
  - ws_summary.txt        WebSocket 简要统计（数量与文本样例）
  - filters_suggestion.json  过滤建议（噪声 host/后缀/关键词 与 候选规则）
  - errors.log            异常与解压失败记录
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
import csv
import gzip
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, parse_qs


@dataclass
class FlowMeta:
    """单个流的关键信息，用于统计与展示。"""

    flow_id: str
    method: str
    url: str
    host: str
    path: str
    status_code: Optional[int]
    req_ct: Optional[str]
    resp_ct: Optional[str]
    resp_size: int


def _read_json(p: Path) -> dict:
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def _safe_get(d: dict, key: str) -> Optional[str]:
    val = d.get(key)
    if val is None:
        return None
    if isinstance(val, (bytes, bytearray)):
        try:
            return val.decode("utf-8", errors="replace")
        except Exception:
            return None
    return str(val)


def _guess_resp_size(session_dir: Path, flow_id: str) -> int:
    """根据已保存的响应正文文件大小估算响应体大小。"""
    for file in session_dir.glob(f"{flow_id}_response_body.*"):
        try:
            return file.stat().st_size
        except Exception:
            continue
    return 0


def _classify(flow: FlowMeta) -> str:
    """基于 host、path、content-type 与常见关键词对流量做粗分类。"""
    host = flow.host.lower()
    path = flow.path.lower()
    req_ct = (flow.req_ct or "").lower()
    resp_ct = (flow.resp_ct or "").lower()

    # 1) 静态资源
    if any(
        path.endswith(ext)
        for ext in (".js", ".css", ".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico", ".ttf", ".woff", ".woff2", ".map")
    ) or resp_ct.startswith(("image/", "text/css", "application/javascript", "font/")):
        return "static_asset"

    # 2) 遥测/日志/同步
    telemetry_kw = ("log", "metric", "report", "collect", "event", "analytics", "sync")
    if (
        any(k in path for k in telemetry_kw)
        or "data.microsoft.com" in host
        or "google.com/chrome-sync" in flow.url.lower()
        or host.startswith("data.")
    ):
        return "telemetry"

    # 3) 心跳/保活
    if "heartbeat" in path:
        return "heartbeat"

    # 4) 候选游戏 API（示例规则，可按需扩展）
    if "api.bilibili.com" in host and ("/x/vas_game/" in path or "/game" in path or "/garb" in path):
        return "game_api_candidate"

    # 5) JSON API（其他）
    if "application/json" in (req_ct + resp_ct):
        return "json_api"

    return "other"


def collect_flows(session_dir: Path) -> List[FlowMeta]:
    flows: List[FlowMeta] = []
    for req_meta in sorted(session_dir.glob("*_request_meta.json")):
        flow_id = req_meta.name.split("_", 1)[0]
        req = _read_json(req_meta)
        url = _safe_get(req, "url") or ""
        method = _safe_get(req, "method") or "GET"
        headers = req.get("headers", {}) if isinstance(req.get("headers"), dict) else {}
        req_ct = headers.get("content-type")

        parsed = urlparse(url)
        host = parsed.netloc
        path = parsed.path or "/"

        # 响应元数据
        resp_meta = session_dir / f"{flow_id}_response_meta.json"
        status_code: Optional[int] = None
        resp_ct: Optional[str] = None
        if resp_meta.exists():
            resp = _read_json(resp_meta)
            status_code = resp.get("status_code")
            r_headers = resp.get("headers", {}) if isinstance(resp.get("headers"), dict) else {}
            resp_ct = r_headers.get("content-type")

        flows.append(
            FlowMeta(
                flow_id=flow_id,
                method=method,
                url=url,
                host=host,
                path=path,
                status_code=status_code,
                req_ct=req_ct,
                resp_ct=resp_ct,
                resp_size=_guess_resp_size(session_dir, flow_id),
            )
        )
    return flows


def _detect_latest_session(root: Path) -> Optional[Path]:
    """在 data/<YYYYMMDD>/<YYYYMMDD_HHMMSS> 中自动检测最新的会话目录。"""
    if not root.exists():
        return None
    candidates: List[Path] = []
    for date_dir in sorted(root.iterdir()):
        if not date_dir.is_dir():
            continue
        for sess in sorted(date_dir.iterdir()):
            if sess.is_dir():
                candidates.append(sess)
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)


def _read_response_body_path(session_dir: Path, flow_id: str) -> Optional[Path]:
    """返回响应正文文件路径（若存在）。"""
    files = sorted(session_dir.glob(f"{flow_id}_response_body.*"))
    return files[0] if files else None


def _decompress_bytes(data: bytes, encoding: Optional[str]) -> Tuple[bytes, Optional[str]]:
    """按照 content-encoding 解压字节。

    返回：(解压后的字节, 备注字符串/None)
    """
    if not encoding:
        return data, None
    enc = encoding.lower().strip()
    try:
        if enc == "gzip":
            return gzip.decompress(data), None
        if enc == "deflate":
            # zlib header + raw deflate 不确定，尝试两种
            try:
                return zlib.decompress(data), None
            except Exception:
                return zlib.decompress(data, -zlib.MAX_WBITS), None
        if enc == "br":
            try:
                import brotli  # type: ignore

                return brotli.decompress(data), None
            except Exception as e:
                try:
                    import brotlicffi as brotli  # type: ignore

                    return brotli.decompress(data), None
                except Exception:
                    return data, f"skip br (no brotli): {e}"
        # 其他未知编码，直接返回
        return data, f"unknown encoding: {enc}"
    except Exception as e:  # 解压失败
        return data, f"decompress error: {type(e).__name__}: {e}"


def _looks_like_text(b: bytes) -> bool:
    try:
        b.decode("utf-8")
        return True
    except Exception:
        return False


def summarize(flows: List[FlowMeta], session_dir: Path, out_dir: Path) -> Tuple[dict, str]:
    """生成 JSON 摘要与 Markdown 报告，并在 out_dir 写出索引/样本/统计。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    dec_dir = out_dir / "decompressed"
    json_dir = out_dir / "json"
    dec_dir.mkdir(exist_ok=True)
    json_dir.mkdir(exist_ok=True)
    errors: List[str] = []

    by_cat: Dict[str, List[FlowMeta]] = defaultdict(list)
    host_counter = Counter()
    endpoint_counter = Counter()
    status_counter = Counter()
    qp_counter = Counter()

    # WebSocket 简要统计
    ws_files = sorted(session_dir.glob("ws_*.txt")) + sorted(session_dir.glob("ws_*.bin"))
    ws_summary = {
        "total_files": len(ws_files),
        "c2s": len([p for p in ws_files if "_c2s." in p.name]),
        "s2c": len([p for p in ws_files if "_s2c." in p.name]),
        "text_samples": [],
    }
    for p in ws_files[:5]:
        if p.suffix == ".txt":
            try:
                content = p.read_text(encoding="utf-8", errors="replace")
                ws_summary["text_samples"].append({"file": p.name, "preview": content[:200]})
            except Exception as e:
                errors.append(f"ws read error {p.name}: {e}")

    # CSV 索引初始化
    csv_path = out_dir / "flows_index.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fcsv:
        writer = csv.writer(fcsv)
        writer.writerow(["id", "method", "host", "path", "status", "category", "req_ct", "resp_ct", "resp_size", "dec_size", "json_ok"])

    for f in flows:
        cat = _classify(f)
        by_cat[cat].append(f)
        host_counter[f.host] += 1
        endpoint_counter[(f.method, f.host, f.path)] += 1
        if f.status_code is not None:
            status_counter[f.status_code] += 1
        # 统计常见查询参数键
        q = urlparse(f.url).query
        if q:
            for k in parse_qs(q).keys():
                qp_counter[k] += 1

        # 解压正文并尝试 JSON 解析
        dec_size = 0
        json_ok = False
        body_path = _read_response_body_path(session_dir, f.flow_id)
        if body_path is not None:
            # 读取响应 meta 获取 content-encoding/content-type
            encoding = None
            resp_meta_p = session_dir / f"{f.flow_id}_response_meta.json"
            if resp_meta_p.exists():
                try:
                    resp_meta = _read_json(resp_meta_p)
                    encoding = (resp_meta.get("headers", {}) or {}).get("content-encoding")
                except Exception as e:
                    errors.append(f"read resp_meta error {f.flow_id}: {e}")

            raw = body_path.read_bytes()
            dec, note = _decompress_bytes(raw, encoding)
            if note:
                errors.append(f"{f.flow_id} {note}")
            dec_size = len(dec)

            saved = False
            if (f.resp_ct or "").lower().startswith("application/json"):
                try:
                    obj = json.loads(dec.decode("utf-8", errors="strict"))
                    (json_dir / f"{f.flow_id}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
                    json_ok = True
                    saved = True
                except Exception:
                    pass
            if not saved:
                if _looks_like_text(dec):
                    (dec_dir / f"{f.flow_id}.txt").write_text(dec.decode("utf-8", errors="replace"), encoding="utf-8")
                else:
                    (dec_dir / f"{f.flow_id}.bin").write_bytes(dec)

        # 追加 CSV 索引行
        with csv_path.open("a", newline="", encoding="utf-8") as fcsv:
            writer = csv.writer(fcsv)
            writer.writerow([
                f.flow_id, f.method, f.host, f.path, f.status_code or "",
                cat, f.req_ct or "", f.resp_ct or "", f.resp_size, dec_size, int(json_ok)
            ])

    total = len(flows)
    def top_n(counter, n=10):
        return [
            {"item": str(k), "count": int(v)} for k, v in counter.most_common(n)
        ]

    # 候选游戏 API（抽样展示）
    game_candidates = [
        {
            "id": f.flow_id,
            "method": f.method,
            "url": f.url,
            "status": f.status_code,
            "resp_ct": f.resp_ct,
        }
        for f in by_cat.get("game_api_candidate", [])[:20]
    ]

    # 过滤建议（按分类统计生成启发式规则）
    noise_hosts = [h for h, _ in host_counter.most_common() if any(h in x.host for x in by_cat.get("telemetry", []) + by_cat.get("static_asset", []))]
    filters_suggestion = {
        "ignore_hosts_top": noise_hosts[:20],
        "static_suffix": [".js", ".css", ".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico", ".ttf", ".woff", ".woff2", ".map"],
        "keyword_rules": {
            "telemetry": ["log", "metric", "report", "collect", "event", "analytics", "sync"],
            "heartbeat": ["heartbeat"],
        },
        "candidate_rules": {
            "host_contains": ["api.bilibili.com"],
            "path_contains_any": ["/x/vas_game/", "/game", "/garb"],
        },
    }

    json_report = {
        "session_dir": str(session_dir),
        "total_http_flows": total,
        "categories": {k: len(v) for k, v in by_cat.items()},
        "top_hosts": top_n(host_counter, 15),
        "top_endpoints": [
            {"method": m, "host": h, "path": p, "count": int(c)}
            for (m, h, p), c in endpoint_counter.most_common(20)
        ],
        "status_codes": {str(k): int(v) for k, v in status_counter.items()},
        "top_query_params": top_n(qp_counter, 20),
        "game_api_samples": game_candidates,
        "ws_summary": ws_summary,
        "filters_suggestion": filters_suggestion,
        "outputs": {
            "index_csv": str((out_dir / "flows_index.csv").resolve()),
            "json_dir": str((out_dir / "json").resolve()),
            "decompressed_dir": str((out_dir / "decompressed").resolve()),
        },
    }

    # Markdown 报告
    def bullets(items: List[str]) -> str:
        return "\n".join(f"- {line}" for line in items)

    md_lines: List[str] = []
    md_lines.append(f"# 采集会话分析报告\n")
    md_lines.append(f"会话目录：`{session_dir}`\n")
    md_lines.append("## 摘要")
    md_lines.append(bullets([
        f"HTTP 流量总数：{total}",
        "各类别计数：" + ", ".join(f"{k}={len(v)}" for k, v in by_cat.items()) or "无",
    ]))

    md_lines.append("\n## Top Host")
    md_lines.extend([f"- {x['item']} ({x['count']})" for x in json_report["top_hosts"]])

    md_lines.append("\n## Top Endpoint（方法 主机 路径）")
    for e in json_report["top_endpoints"]:
        md_lines.append(f"- {e['method']} {e['host']}{e['path']} ({e['count']})")

    md_lines.append("\n## 常见查询参数键")
    for p in json_report["top_query_params"]:
        md_lines.append(f"- {p['item']} ({p['count']})")

    md_lines.append("\n## 候选游戏相关 API（样例）")
    if game_candidates:
        for g in game_candidates:
            md_lines.append(f"- {g['method']} {g['url']} [status={g['status']}, ct={g['resp_ct']}] (id={g['id']})")
    else:
        md_lines.append("- 暂无命中，可在非休赛期再次采集")

    md_lines.append("\n## 噪声/环境流量建议过滤")
    md_lines.extend([
        "- static_asset：JS/CSS/图片/字体等静态资源",
        "- telemetry：日志/埋点/同步（如 data.microsoft.com、chrome-sync、含 log/metrics/collect）",
        "- heartbeat：周期性心跳与保活",
    ])

    md_lines.append("\n## 下一步建议")
    md_lines.extend([
        "- 在非休赛期采集完整对局数据，对比本次报告中的噪声类流量，优先聚焦 JSON API 与 WebSocket。",
        "- 针对候选游戏 API 抽样查看响应 body（JSON），标注状态字段与动作/结果字段。",
        "- 如负载加密，准备 CDP 钩子在加/解密前后截取明文。",
    ])

    md_report = "\n".join(md_lines) + "\n"

    # 附加：写出 errors.log 与 ws_summary.txt
    if errors:
        (out_dir / "errors.log").write_text("\n".join(errors), encoding="utf-8")
    ws_lines = [
        f"total_files: {ws_summary['total_files']}",
        f"c2s: {ws_summary['c2s']}",
        f"s2c: {ws_summary['s2c']}",
        "text_samples:",
    ]
    for s in ws_summary["text_samples"]:
        ws_lines.append(f"- {s['file']}: {s['preview']}")
    (out_dir / "ws_summary.txt").write_text("\n".join(ws_lines), encoding="utf-8")

    # 建议过滤规则写出到 filters_suggestion.json
    (out_dir / "filters_suggestion.json").write_text(
        json.dumps(filters_suggestion, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return json_report, md_report


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="抓包会话离线分析（自动解压/提取 JSON/索引与过滤建议）")
    p.add_argument("--session-dir", default=None, help="一次会话目录路径（默认自动选择 data/ 下最新会话）")
    p.add_argument("--out", default=None, help="输出目录（默认 <session-dir>/analysis）")
    p.add_argument("--root", default="data", help="会话根目录（用于自动检测最新会话），默认 data")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    if args.session_dir:
        session_dir = Path(args.session_dir).expanduser().resolve()
        if not session_dir.exists():
            raise SystemExit(f"会话目录不存在：{session_dir}")
    else:
        root = Path(args.root).expanduser().resolve()
        session_dir = _detect_latest_session(root)
        if not session_dir:
            raise SystemExit("未找到任何会话目录，请指定 --session-dir")

    out_dir = Path(args.out).resolve() if args.out else (session_dir / "analysis")
    out_dir.mkdir(parents=True, exist_ok=True)

    flows = collect_flows(session_dir)
    json_report, md_report = summarize(flows, session_dir, out_dir)

    (out_dir / "report.json").write_text(json.dumps(json_report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text(md_report, encoding="utf-8")

    print(f"[INFO] 已生成分析报告：{out_dir / 'report.md'}")
    # 在仓库根落一份摘要，便于快速查看
    root_md = Path.cwd() / "analysis_latest.md"
    root_md.write_text(md_report, encoding="utf-8")
    print(f"[INFO] 摘要已写入仓库根：{root_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
