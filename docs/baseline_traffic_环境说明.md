# 基础环境流量说明（休赛期/非对局）

本文基于 `data/20251201/20251201_182324/` 的样本，对“基础环境流量”做归类说明，帮助后续区分对局相关数据。

## 类别与特征
- 心跳/保活（heartbeat）
  - 例：`api.bilibili.com/x/vas_game/home/Heartbeat`（周期性 200 OK，Content-Type: application/json; body 常为 Brotli 压缩）
  - 作用：页面与游戏容器的在线状态、活跃上报。
  - 处理：标记为环境流量，但保留时间线用于判断在线/活跃区间。
- 匹配状态（match state）
  - 例：`api.bilibili.com/x/vas_game/match/state`（在匹配页或匹配尝试时出现）
  - 作用：轮询/查询当前匹配状态；可能包含队列、房间、票据等标识。
  - 处理：高优先级关注；与对局开始/结束时间密切相关。
- 账户/导航信息（account/nav）
  - 例：`api.bilibili.com/x/web-interface/nav`
  - 作用：登录态、会员信息、偏好等；携带鉴权 Cookie/CSRF。
  - 处理：仅用于鉴权与上下文；敏感，严格脱敏存储与展示。
- 站内消息/未读（message/unread）
  - 例：`api.vc.bilibili.com/session_svr/v1/session_svr/single_unread`
  - 作用：非游戏核心逻辑，站内信通知类。
  - 处理：标记为噪声，默认过滤。
- 配置/静态资源（static/config）
  - 例：`i0.hdslb.com/bfs/polaris_web_conf/.../event.cnf`、图片 `*.webp`、脚本 `*.js`、样式 `*.css`、字体 `*.woff2`
  - 作用：页面静态资源与策略配置。
  - 处理：标记为静态；仅在调试加载异常时关注。
- 遥测/埋点/同步（telemetry/sync）
  - 例：`mobile.events.data.microsoft.com/OneCollector`、`clients4.google.com/chrome-sync`、`vscode-sync.trafficmanager.net`
  - 作用：浏览器/扩展/编辑器的遥测与同步，与游戏无关。
  - 处理：统一归为噪声，默认过滤。

## 建议过滤策略（启发式）
- Host 过滤（噪声/静态）：
  - `clients4.google.com`、`mobile.events.data.microsoft.com`、`*.trafficmanager.net`、`data.*`（通用遥测）
  - `*.hdslb.com` 中的图片/字体/脚本等静态后缀（.png/.jpg/.webp/.ico/.svg/.js/.css/.woff2）
- Path 关键字：
  - 包含 `log`/`metric`/`collect`/`event`/`analytics`/`sync` 的请求归为遥测
  - 包含 `heartbeat` 的请求归为保活

## 对局前的准备与关注点
- 鉴权：请求头常含 `cookie`（SESSDATA、csrf/bili_jct 等）；任何对外分享或入库前必须脱敏/删除。
- 压缩体：响应体常为 Brotli（content-encoding: br），需要解压后再做字段分析。
- 关键接口：优先观察 `match/state` 与后续出现的对局事件相关 JSON/WS；建立白名单以便后期特征抽取。

> 说明：以上分类与策略将随着对局数据出现而迭代。建议先用 `scripts/analyze_captures.py` 生成报告（report.md/json），复核 Top Host/Endpoint 与候选游戏 API，再细化白名单与字段字典。

