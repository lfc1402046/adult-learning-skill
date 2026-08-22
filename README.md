# Adult Learning Skill — 基于认知科学的高效学习工具集

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**把"知道"变成"做到"。**

基于认知科学与神经科学实证研究，提供系统化的**学习策略 + 记忆偏好诊断 + 间隔重复调度 + 个性化训练计划**一站式工具集。

---

## ✨ 4 大核心能力

| 能力 | 功能 | 典型场景 |
|---|---|---|
| 🧠 **学习画像诊断** | VARK 量表 4 题 → 个性化画像 | "我到底适合图文还是视频？" |
| 📊 **认知差分析** | 7 大策略使用频率自评 → Top 5 缺口 | "我哪里该重点补？" |
| 🎴 **间隔重复调度** | SM-2 算法（Anki 同款） | "这张卡多久复习一次？" |
| 📅 **训练计划生成** | 画像 + 缺口 → N 周计划 | "我下周该学什么？" |

---

## 📦 项目结构

```
adult-learning-skill/
├── SKILL.md                       # AI Agent 技能文档（Prompt 规范）
├── README.md                      # 本文件
├── LICENSE
├── adult_learning/                # 核心包（4 个模块）
│   ├── __init__.py               # 统一导出
│   ├── models.py                 # 数据模型（Card / Profile / Plan）
│   ├── assessor.py               # 量表评分 + 画像生成 + 认知差
│   ├── scheduler.py              # SM-2 间隔重复算法
│   ├── planner.py                # 个性化训练计划生成
│   └── strategies.py             # 7 大策略知识库
├── cli.py                         # 命令行入口（4 个子命令）
└── tests/
    └── test_core.py              # 单元测试（unittest）
```

---

## 🚀 快速开始

```bash
git clone https://github.com/lfc1402046/adult-learning-skill.git
cd adult-learning-skill

# 1. 交互式评估学习画像
python cli.py assess

# 2. 生成 30 天训练计划（每天 30 分钟）
python cli.py plan --days 30 --minutes 30 --save my_plan.md

# 3. 演示间隔重复调度
python cli.py schedule

# 4. 看测试题
python cli.py quiz

# 5. 跑单元测试
python -m unittest tests.test_core -v
```

---

## 📊 效果示例

### 命令 1：`assess --demo`

```
【学习画像】
  V(视觉)  4  ████████
  A(听觉)  2  ████
  R(读写)  5  ██████████
  K(动手)  1  ██

优势维度: R
次优势维度: V
推荐策略: generation, retrieval, self_explanation, metacognition, spacing

🎯 认知差 Top 5：
  1. 提取练习（Retrieval Practice）: 当前 1/周，目标 4/周（差 3，优先级：高）
  2. 自我解释（Self-Explanation）: 当前 1/周，目标 4/周（差 3，优先级：高）
  ...
```

### 命令 2：`plan --days 30 --minutes 30`

```
📅 训练计划总览（30 天，每天 30 分钟）

第 1 周 · 基础建立（提取练习 + 间隔重复）
  • 每天 30 分钟，用「闭卷回忆法」复盘昨日所学
  • 为 5-10 个核心知识点制作抽认卡（Anki）
  • 睡前 5 分钟「过电影」：闭眼回放今天学的内容
  • 周末做一次综合自测，向自己讲解本周内容

第 2 周 · 应用画像推荐策略：生成效应 + 自我解释
  • 应用「生成效应」：用自己的话总结（不照抄）
  • 应用「生成效应」：向他人传授（费曼技巧）
  • ...

第 3 周 · 补认知差：提取练习（Retrieval Practice）
  ...
```

### 命令 3：`schedule`

```
🎴 间隔重复调度演示（SM-2 算法）

假设你复习了这 5 张卡，quality 评分依次为：4, 5, 2, 4, 5

  c1 q=4 →  EF=2.50  interval=1天  下次复习: 2026-08-23
  c2 q=5 →  EF=2.60  interval=1天  下次复习: 2026-08-23
  c3 q=2 →  EF=2.18  interval=1天  下次复习: 2026-08-23  ← 答错，重置
  c4 q=4 →  EF=2.50  interval=1天  下次复习: 2026-08-23
  c5 q=5 →  EF=2.60  interval=1天  下次复习: 2026-08-23
```

---

## 🔬 核心算法：SM-2 间隔重复

这是 Anki、SuperMemo 等全球数千万用户使用的间隔重复算法（1985 年 Piotr Wozniak 提出）：

```python
from datetime import date
from adult_learning import Card, sm2_update

card = Card(card_id="c1", front="问题", back="答案")

# 用户答对了，但犹豫了一下 → quality=4
log = sm2_update(card, quality=4)
# → EF ≈ 2.50, interval = 1 天

# 明天又答对 → interval 变成 6 天
sm2_update(card, quality=5)

# 第 8 天再答对 → interval ≈ 15 天（按 EF 倍数）
sm2_update(card, quality=5)
```

**核心公式：**

```
EF' = EF + (0.1 - (5-q) * (0.08 + (5-q) * 0.02))
EF 下限 = 1.3

if q < 3:  # 答错
    interval = 1, repetitions = 0
elif repetitions == 1:
    interval = 1
elif repetitions == 2:
    interval = 6
else:
    interval = round(prev_interval * EF)
```

---

## 🧪 作为 Python 包使用

```python
from adult_learning import (
    build_profile, compute_cognitive_gaps,
    build_training_plan, sm2_update, Card,
)

# 1. 生成画像
profile = build_profile({"A1": 4, "A2": 2, "A3": 5, "A4": 1})
print(profile.summary())

# 2. 计算认知差
gaps = compute_cognitive_gaps({"U1": 1, "U2": 2, "U3": 1, "U4": 3, "U5": 2, "U6": 1, "U7": 2})
print(gaps[0].strategy_name, "差", gaps[0].gap)

# 3. 生成计划
plan = build_training_plan(profile, duration_days=30, daily_minutes=30, gaps=gaps)
print(plan.to_markdown())
```

---

## 📚 七大策略速览

| ID | 名称 | 一句话 |
|---|---|---|
| `retrieval` | 提取练习 | 合上书默写/自我提问，比重读更有效 |
| `spacing` | 间隔重复 | 不同间隔复习，对抗遗忘曲线 |
| `interleaving` | 交错学习 | 混着练相似题，长期效果更好 |
| `dual_coding` | 双重编码 | 图+文结合，2 个记忆通道 |
| `generation` | 生成效应 | 主动总结/教别人 |
| `self_explanation` | 自我解释 | 追问为什么，暴露知识盲点 |
| `metacognition` | 元认知监控 | 计划-监控-评价（PDCA）|

完整定义见 `adult_learning/strategies.py` 或原 `SKILL.md`。

---

## 🎯 与 SKILL.md 的关系

- **`SKILL.md`**：给 AI Agent 看的技能定义（触发条件、工作流程、设计原则）
- **`adult_learning/`**：纯 Python 实现，不依赖任何 Agent，可独立运行
- **`cli.py`**：命令行界面，方便人和测试
- **`tests/`**：单元测试，验证算法正确性

三者构成完整的 `adult-learning-skill`：

```
SKILL.md（规范）+ adult_learning/（实现）+ tests/（验证）= 可信的技能系统
```

---

## License

MIT — 随便用，保留出处链接即可。