# Bilibili 出品的游戏：魔卡学园 RL agent Project

*This project is aimed at developing a Reinforcement Learning (RL) agent for the game "Moka Academy" produced by Bilibili. The agent will be capable of autonomously learning and optimizing strategies within the game environment to easily improve ranking tiers, primarily for leaderboard climbing.*

本项目旨在为 Bilibili 出品的游戏《魔卡学园》开发一个强化学习（RL）智能体。该智能体将能够在游戏环境中自主学习和优化策略，以轻松提升排位段位，主要为了刷榜。

至于原因，因为魔卡学院8分运气2分实力，$$卡组+实力=期望胜率 \ge 60\%\ \ 几乎不太可能$$因此要花大量时间，但是奖励又要大魔导士才能拿，娱乐而已，肝之如甚，实属不值。正逢本学期学习RL，遂萌生此念，小试身手。

### 网址：https://www.bilibili.com/blackboard/garb/game.html?f_source=zhibo&from=pclive
---
# - 目前规划如下：
- 注意到这是个网页端，回合制，交锋不甚频繁的卡牌游戏
# Step1 ：环境搭建
- ### 1 、 在网页内逆向分析游戏数据交互协议，抓包分析，看看是否加密，如果可以拿到状态变化的明码，就可以直接用于state representation
    采用工具：python + mitmproxy
- ### 2 、 Infra搭建，追踪抓包，实时追踪游戏状态，存储游戏数据，并且能自动化操作游戏（模拟点击，选卡等）
- ### 3 、 环境封装，基于OpenAI Gym标准，封装游戏环境，定义state, action, reward等
---
# Step2 ：智能体开发
- ### 1 、 主要思路（from 林濯）：先IL，用我的数据offline训练一个初始模型，然后用RL训练，调包即可