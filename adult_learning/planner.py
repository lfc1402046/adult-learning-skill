"""
个性化训练计划生成器
基于学习画像 + 时间预算 + 认知差，生成 N 周训练计划
"""

from .models import TrainingPlan, LearningProfile
from .strategies import STRATEGIES
from .assessor import compute_cognitive_gaps


def build_training_plan(
    profile: LearningProfile,
    duration_days: int = 30,
    daily_minutes: int = 30,
    gaps: list = None,
) -> TrainingPlan:
    """
    生成个性化训练计划

    阶段设计：
      Week 1: 基础建立（提取练习 + 间隔重复）
      Week 2: 巩固（交错学习 + 推荐策略）
      Week 3+: 深化（认知差最大者优先补）
    """
    phases = []
    weeks = duration_days // 7

    # Week 1：基础建立（所有用户的通用基础）
    phases.append({
        "week": 1,
        "focus": "基础建立（提取练习 + 间隔重复）",
        "tasks": [
            f"每天 {daily_minutes} 分钟，用「闭卷回忆法」复盘昨日所学",
            f"为 5-10 个核心知识点制作抽认卡（Anki）",
            "睡前 5 分钟「过电影」：闭眼回放今天学的内容",
            "周末做一次综合自测，向自己讲解本周内容",
        ],
    })

    # Week 2：根据画像推荐
    week2_focus = []
    week2_tasks = []
    for sid in profile.recommended_strategies[:3]:
        if sid in STRATEGIES:
            strategy = STRATEGIES[sid]
            week2_focus.append(strategy["name"])
            # 选 2 个方法作为本周任务
            for m in strategy["methods"][:2]:
                week2_tasks.append(f"应用「{strategy['name']}」：{m}")
    phases.append({
        "week": 2,
        "focus": "应用画像推荐策略：" + " + ".join(week2_focus[:2]),
        "tasks": week2_tasks[:5] or ["复习 Week 1 内容，加深印象"],
    })

    # Week 3+：补认知差最大的策略
    if gaps:
        for w in range(3, weeks + 1):
            top_gap = gaps[(w - 3) % len(gaps)] if gaps else None
            if not top_gap:
                break
            strategy = STRATEGIES.get(top_gap.strategy_id, {})
            tasks = [
                f"重点补「{strategy.get('name', top_gap.strategy_name)}」（当前 {top_gap.current_freq}/周，目标 {top_gap.target_freq}/周）",
            ]
            for m in strategy.get("methods", [])[:3]:
                tasks.append(f"  - {m}")
            phases.append({
                "week": w,
                "focus": f"补认知差：{strategy.get('name', top_gap.strategy_name)}",
                "tasks": tasks,
            })

    # 元认知贯穿
    if not any("PDCA" in str(p["tasks"]) for p in phases):
        phases.append({
            "week": weeks,
            "focus": "复盘与调整（元认知 PDCA）",
            "tasks": [
                "Plan：下周要学什么、用什么策略",
                "Do：执行，记录注意力走神次数",
                "Check：周末对照画像看是否进步",
                "Act：调整下周策略组合",
            ],
        })

    return TrainingPlan(
        duration_days=duration_days,
        daily_minutes=daily_minutes,
        phases=phases,
    )


def print_plan_summary(plan: TrainingPlan) -> str:
    """返回可读的训练计划摘要"""
    lines = [
        f"📅 训练计划总览（{plan.duration_days} 天，每天 {plan.daily_minutes} 分钟）",
        "=" * 60,
    ]
    for phase in plan.phases:
        lines.append(f"\n第 {phase['week']} 周 · {phase['focus']}")
        for task in phase["tasks"]:
            lines.append(f"  • {task}")
    return "\n".join(lines)