"""
命令行入口 - adult-learning-skill
用法：
    python cli.py assess --interactive       # 交互式评估
    python cli.py plan --days 30 --minutes 30  # 生成训练计划
    python cli.py schedule --cards cards.json  # 间隔重复调度演示
    python cli.py quiz                       # 出 VARK 测试题
"""

import sys
import argparse
import json
from datetime import date, timedelta

from adult_learning import (
    build_profile, compute_cognitive_gaps, build_training_plan,
    print_plan_summary, schedule_summary, due_cards,
    STRATEGIES,
    VARK_QUESTIONS, DEPTH_QUESTIONS, STRATEGY_USAGE_QUESTIONS,
)
from adult_learning.models import Card
from adult_learning.scheduler import sm2_update


def cmd_assess(args):
    """评估学习画像"""
    if args.demo:
        # 演示模式：使用预设答案
        vark = {"A1": 4, "A2": 2, "A3": 5, "A4": 1}    # 读写型为主
        usage = {"U1": 1, "U2": 2, "U3": 1, "U4": 3, "U5": 2, "U6": 1, "U7": 2}
    else:
        # 交互式
        print("📊 VARK 信息输入偏好（1-5 分）")
        vark = {}
        for q in VARK_QUESTIONS:
            while True:
                try:
                    score = int(input(f"  {q['id']}. {q['text']}\n     评分 (1-5): "))
                    if 1 <= score <= 5:
                        vark[q['id']] = score
                        break
                except ValueError:
                    pass

        print("\n🧠 7 大策略当前使用频率（1-5 分，每周次数）")
        usage = {}
        for q in STRATEGY_USAGE_QUESTIONS:
            while True:
                try:
                    score = int(input(f"  {q['id']}. {q['text']}\n     评分 (1-5): "))
                    if 1 <= score <= 5:
                        usage[q['id']] = score
                        break
                except ValueError:
                    pass

    profile = build_profile(vark)
    print(f"\n{profile.summary()}")

    gaps = compute_cognitive_gaps(usage)
    if gaps:
        print(f"\n🎯 认知差 Top 5（差距越大越优先补）：")
        for i, g in enumerate(gaps[:5], 1):
            print(f"  {i}. {g.strategy_name}: 当前 {g.current_freq}/周，目标 {g.target_freq}/周 "
                  f"（差 {g.gap}，优先级：{g.priority}）")


def cmd_plan(args):
    """生成训练计划"""
    # 演示用画像：读写型
    demo_vark = {"A1": 4, "A2": 2, "A3": 5, "A4": 1}
    demo_usage = {"U1": 1, "U2": 2, "U3": 1, "U4": 3, "U5": 2, "U6": 1, "U7": 2}

    profile = build_profile(demo_vark)
    gaps = compute_cognitive_gaps(demo_usage)

    plan = build_training_plan(
        profile,
        duration_days=args.days,
        daily_minutes=args.minutes,
        gaps=gaps,
    )

    print(print_plan_summary(plan))

    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            f.write(plan.to_markdown())
        print(f"\n✅ 计划已保存到 {args.save}")


def cmd_schedule(args):
    """演示间隔重复调度"""
    # 创建一些示例卡
    cards = [
        Card(card_id=f"c{i}", front=f"知识点 {i}", back=f"答案 {i}") for i in range(1, 6)
    ]

    # 模拟用户对每张卡答了不同 quality
    print("🎴 间隔重复调度演示（SM-2 算法）\n")
    print("假设你复习了这 5 张卡，quality 评分依次为：4, 5, 2, 4, 5\n")

    qualities = [4, 5, 2, 4, 5]
    for card, q in zip(cards, qualities):
        log = sm2_update(card, q)
        print(f"  {card.card_id} q={q} →  EF={card.ease_factor:.2f}  "
              f"interval={card.interval}天  下次复习: {log.next_due}")

    print(f"\n📅 调度概览：")
    summary = schedule_summary(cards)
    for k, v in summary.items():
        print(f"  {k}: {v}")


def cmd_quiz(args):
    """出 VARK 测试题"""
    print("📝 VARK 信息输入偏好测试")
    print("=" * 60)
    print("评分标准：1=很少  2=偶尔  3=一般  4=经常  5=总是\n")
    for q in VARK_QUESTIONS:
        print(f"  {q['id']}. {q['text']}")
    print(f"\n共 {len(VARK_QUESTIONS)} 题。回答后运行 `python cli.py assess` 即可生成画像。")


def main():
    parser = argparse.ArgumentParser(
        description="adult-learning-skill - 基于认知科学的高效学习工具",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # assess
    p_assess = sub.add_parser("assess", help="评估学习画像")
    p_assess.add_argument("--demo", action="store_true", help="用预设答案演示")
    p_assess.add_argument("--interactive", action="store_true", help="交互式问答（默认）")
    p_assess.set_defaults(func=cmd_assess)

    # plan
    p_plan = sub.add_parser("plan", help="生成训练计划")
    p_plan.add_argument("--days", type=int, default=30, help="计划天数")
    p_plan.add_argument("--minutes", type=int, default=30, help="每天学习分钟数")
    p_plan.add_argument("--save", help="保存到文件路径")
    p_plan.set_defaults(func=cmd_plan)

    # schedule
    p_sched = sub.add_parser("schedule", help="演示间隔重复调度（SM-2）")
    p_sched.set_defaults(func=cmd_schedule)

    # quiz
    p_quiz = sub.add_parser("quiz", help="出 VARK 测试题")
    p_quiz.set_defaults(func=cmd_quiz)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()