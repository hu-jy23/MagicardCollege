# 抓包数据分析说明

本文档介绍 `scripts/analyze_captures.py` 的分析维度、分类规则与输出结果，帮助在正式对局前用“基础流量”建立过滤与归类基线。

## 分析目标
- 汇总一次会话的 HTTP 请求/响应（基于 `*_request_meta.json` / `*_response_meta.json` 与正文文件大小）。
- 统计 Top 主机、Top 接口（方法/主机/路径）、常见查询参数键、状态码分布。
- 粗分类流量，区分：`static_asset`、`telemetry`、`heartbeat`、`game_api_candidate`、`json_api`、`other`。

## 分类规则（启发式）
- static_asset：后缀（.js/.css/.png/.jpg/.webp/.svg/.ico/.ttf/.woff/.woff2/.map）或响应 Content-Type 为 `image/*`、`text/css`、`application/javascript`、`font/*`。
- telemetry：URL 中包含 `log/metric/report/collect/event/analytics/sync`，或常见遥测域名（如 `data.microsoft.com`、`google.com/chrome-sync`、`data.*`）。
- heartbeat：URL 包含 `heartbeat`（不区分大小写）。
- game_api_candidate：主机含 `api.bilibili.com` 且路径包含 `/x/vas_game/`、`/game` 或 `/garb`。
- json_api：请求或响应 Content-Type 包含 `application/json`（未被以上匹配）。

以上规则可在后续迭代中根据新数据调整。

## 输出内容
- `report.json`：机器可读统计，含：总量、各类别计数、Top 主机/接口、状态码分布、查询参数 Top 列表、候选游戏 API 样例。
- `report.md`：摘要报告，便于快速筛查与沟通。

## 使用方法
最简：自动选择 `data/` 下最新会话并分析
```
python scripts/analyze_captures.py
```
指定会话与输出目录：
```
python scripts/analyze_captures.py \
  --session-dir <一次会话目录> \
  --out <输出目录，可省略，默认 <session-dir>/analysis>
```
运行后在输出目录查看：
- `report.md`/`report.json` 摘要
- `flows_index.csv` 流量索引
- `json/` 解压并解析成功的 JSON 样本
- `decompressed/` 解压后的正文（txt/bin/json）
- `ws_summary.txt` WebSocket 简要统计
- `filters_suggestion.json` 过滤建议
- `errors.log` 解压失败/异常记录

## 建议工作流
1. 在休赛期先采集“基础流量”，运行本分析建立噪声基线（遥测、静态资源、心跳）。
2. 在对局期再采集对战数据，运行相同分析，优先关注新出现或高频的 `json_api` 与 `game_api_candidate`，逐个查看 `*_response_body.*` 内容。
3. 对确认的关键接口，另建白名单与字段字典，方便后续特征工程与环境封装。
