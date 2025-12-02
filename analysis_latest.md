# 采集会话分析报告

会话目录：`/home/hjy/RL/MagicardCollege/data/20251201/20251201_182324`

## 摘要
- HTTP 流量总数：222
- 各类别计数：other=16, json_api=15, static_asset=9, game_api_candidate=130, telemetry=25, heartbeat=27

## Top Host
- api.bilibili.com (161)
- data.bilibili.com (15)
- api.vc.bilibili.com (8)
- i1.hdslb.com (7)
- i0.hdslb.com (3)
- vscode-sync.trafficmanager.net (3)
- mobile.events.data.microsoft.com (3)
- www.bilibili.com (2)
- wallet.okx.cab (2)
- s1.hdslb.com (2)
- clients4.google.com (2)
- mp.weixin.qq.com (2)
- google.com (2)
- www.msftconnecttest.com (2)
- ipv6.msftconnecttest.com (2)

## Top Endpoint（方法 主机 路径）
- GET api.bilibili.com/x/vas_game/match/state (121)
- GET api.bilibili.com/x/vas_game/home/Heartbeat (27)
- POST data.bilibili.com/v2/log/web (10)
- GET api.vc.bilibili.com/session_svr/v1/session_svr/single_unread (8)
- GET data.bilibili.com/log/web (5)
- GET i0.hdslb.com/bfs/polaris_web_conf/polaris/webcnf/event.cnf (3)
- GET vscode-sync.trafficmanager.net/v1/manifest (3)
- POST mobile.events.data.microsoft.com/OneCollector/1.0 (3)
- GET api.bilibili.com/x/web-interface/nav (2)
- GET api.bilibili.com/x/kv-frontend/namespace/data (2)
- GET api.bilibili.com/x/vas_game/home/GetSetting (2)
- GET api.bilibili.com/x/vas_game/room/get_player_card_group_list (2)
- GET i1.hdslb.com/bfs/activity-plat/static/a370089fc7c797ab7a9d638df8c9cbf7/5zU98H5TSJ.png@.webp (2)
- POST clients4.google.com/chrome-sync/command/ (2)
- POST mp.weixin.qq.com/mp/jsmonitor (2)
- POST google.com/domainreliability/upload (2)
- GET www.msftconnecttest.com/connecttest.txt (2)
- GET ipv6.msftconnecttest.com/connecttest.txt (2)
- GET i1.hdslb.com/bfs/polaris_web_conf/polaris/webcnf/event.cnf (2)
- GET www.bilibili.com/blackboard/garb/game.html (1)

## 常见查询参数键
- csrf (159)
- reported_data (145)
- tid (121)
- msg_type (27)
- source (27)
- build (13)
- content_type (10)
- logid (10)
- disable_compression (10)
- mobi_app (8)
- unread_type (8)
- web_location (8)
- os (5)
- uipk (5)
- trid (5)
- deadline (5)
- og (5)
- mid (5)
- nbs (5)
- platform (5)

## 候选游戏相关 API（样例）
- GET https://api.bilibili.com/x/vas_game/home/AnchorBenefitsShare?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000009)
- GET https://api.bilibili.com/x/vas_game/home/GetSetting?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000015)
- GET https://api.bilibili.com/x/vas_game/home/Home?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000018)
- GET https://api.bilibili.com/x/vas_game/room/get_player_card_group_list?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000026)
- GET https://api.bilibili.com/x/vas_game/game/CheckPlayGame?csrf=37fe8cd65018f390c130228009f7c998&game_mode=2 [status=200, ct=application/json; charset=utf-8] (id=0000030)
- GET https://api.bilibili.com/x/vas_game/home/GetSetting?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000032)
- POST https://api.bilibili.com/x/vas_game/match/start?csrf=37fe8cd65018f390c130228009f7c998 [status=200, ct=application/json; charset=utf-8] (id=0000033)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000036)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000037)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000038)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000040)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000042)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000043)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000044)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000045)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000046)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000047)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000048)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000049)
- GET https://api.bilibili.com/x/vas_game/match/state?csrf=37fe8cd65018f390c130228009f7c998&reported_data=%7B%22room_id%22:0,%22url%22:%22%22,%22platform%22:%22%22,%22mid%22:0,%22buvid%22:%22A021D0B3-4095-C917-91E1-DEBAB5CA73DF15677infoc%22,%22timestamp%22:0,%22mobile_app%22:%22%22,%22build%22:0,%22ip%22:%22%22,%22device%22:%22%22,%22game_id%22:%22%22,%22spmid%22:%22333.40162.card-battle-mode.matching%22%7D&tid=M1323981467373643692 [status=200, ct=application/json; charset=utf-8] (id=0000051)

## 噪声/环境流量建议过滤
- static_asset：JS/CSS/图片/字体等静态资源
- telemetry：日志/埋点/同步（如 data.microsoft.com、chrome-sync、含 log/metrics/collect）
- heartbeat：周期性心跳与保活

## 下一步建议
- 在非休赛期采集完整对局数据，对比本次报告中的噪声类流量，优先聚焦 JSON API 与 WebSocket。
- 针对候选游戏 API 抽样查看响应 body（JSON），标注状态字段与动作/结果字段。
- 如负载加密，准备 CDP 钩子在加/解密前后截取明文。

```bash
 分析结果（离线报告浏览）

  - 汇总概况
      - analysis_latest.md:1 显示 HTTP 流量总数 222，分类：game_api_candidate≈130、heartbeat≈27、telemetry≈25、static_asset≈9、json_api≈15、
        other≈16。
      - data/20251201/20251201_182324/analysis/flows_index.csv:1 已生成索引，含分类、解压大小与 JSON 解析是否成功标记。
      - data/20251201/20251201_182324/analysis/ws_summary.txt:1 显示本次 WS 文件 0（休赛期/未入战斗阶段常见）。
  - 关键样例（已解压并解析为 JSON）
      - 开始匹配（拿到 tid）
          - data/20251201/20251201_182324/analysis/json/0000033.json:1
          - 结论：code=0，data.tid=M1323981467373643692。后续 match/state 轮询可用此 tid 关联。
      - 匹配状态轮询（核心状态位）
          - data/20251201/20251201_182324/analysis/json/0000040.json:1
          - 结论：data.state=1、mode=2、expected_waiting_time、card_group_id 等。为“对战阶段机位”的高价值字段，后续入战应出现更多状态变化/字
            段扩展。
      - 首页/个人与赛季信息（上下文）
          - data/20251201/20251201_182324/analysis/json/0000018.json:1
          - 结论：包含 user_info、season_info、mission 等。用于初始化上下文，非对战状态但可用于账号/赛季标签。
      - 卡组列表（对局配置上下文）
          - data/20251201/20251201_182324/analysis/json/0000026.json:1
          - 结论：card_groups 与 is_selected 指明当前使用卡组，便于入战时附带 deck 上下文。
      - 心跳（保活/时序锚点）
          - flows_index.csv:1 中多条 /x/vas_game/home/Heartbeat，解压成功（dec_size≈211，json_ok=1），如 data/20251201/20251201_182324/
            analysis/json/0000199.json:1。
          - 结论：携带 timestamp、game_info(简要)、msg_type；可作时间线锚点，但非对战事件承载。
  - 噪声/环境流量（建议默认过滤）
      - 浏览器/系统遥测与同步：vscode-sync.trafficmanager.net、mobile.events.data.microsoft.com、clients4.google.com 等（flows_index.csv:1 有
        记录）。
      - 静态/配置：i*.hdslb.com 的图片/字体/脚本与 event.cnf；已在 filters_suggestion.json:1 输出静态后缀与常见主机建议。
      - 站内消息未读：api.vc.bilibili.com/.../single_unread，非对战核心。
  - 发现的问题/注意点
      - 解压：大部分 br 已成功解压；errors.log:1 仅 1 条 “skip br (no brotli): decoder failed”（可能个别响应体特例或环境差异）。你已在
        Windows 装好 brotli/brotlicffi，建议在本机运行同一分析以验证是否 0 异常。
      - WebSocket：休赛期/未入战斗不出现 WS 正常；战斗期预期将出现 WS 或更高频/更丰富的 JSON 事件，插件已就绪会自动落盘 ws_*。

  结论

  - 现阶段“基础浏览/匹配”路径的主要接口与字段已清晰：match/start→tid→match/state（state/mode/expected_waiting_time/card_group_id）、home/、
    room/、heartbeat。
  - 噪声与静态资产范围明确，filters_suggestion.json:1 可直接作后续过滤基线。
  - 后续抓到“战斗期”包时，可快速聚焦“新增或显著增多”的 JSON/WS 事件，并与 tid/心跳时间线关联，定位对战状态变化。

  下一步：抓取战斗期数据（建议流程）

  - 启动抓包（脚本注入浏览器代理）
      - 不走梯子：python scripts/mitm_capture.py --port 8080 --data-dir D:\data
      - 走梯子：python scripts/mitm_capture.py --port 8080 --upstream http://127.0.0.1:7890 --data-dir D:\data（关闭 Clash 的 System Proxy）
  - 进入游戏页，选择卡组，点击开始匹配，等待入战斗
      - 目标：覆盖“开始匹配→匹配中→入战→对战中多个回合→战斗结束”的完整链路
      - 抓包期间保持页面聚焦，避免切换导致系统遥测突增
  - 战斗结束后 Ctrl + C 优雅退出（终端会打印此次会话目录）
  - 立刻离线分析并生成报告
      - 最简：python scripts/analyze_captures.py（自动识别 data 下最新会话）
      - 查看：会话目录的 analysis/report.md 与 json/、decompressed/、flows_index.csv、ws_summary.txt
  - 关注重点
      - 是否出现 ws_* 文件（若有，ws_summary.txt:1 会列出文本样例）
      - 新增或高频的 game_api_candidate 端点，特别是回合事件、动作确认、结果结算等
      - match/state 的 state/子字段是否发生显著扩展或新增，结合 tid 形成完整时间线

  需要我继续在分析脚本里加“关键字段提取与事件时间线（含 timestamp_start/end，解析 match/state 与 heartbeat，按 tid 归并）”吗？我可以在下一轮
  把它做成一个 timeline.csv + key_fields.json，直接帮你快速定位战斗时序与事件载体。
  ```