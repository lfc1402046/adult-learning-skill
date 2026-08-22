"""
adult-learning-skill - Python 实现包
基于认知科学的高效学习工具集：诊断画像、间隔重复调度、个性化训练计划
"""

__version__ = "1.0.0"

from .models import LearningProfile, Card, ReviewLog, TrainingPlan, CognitiveGap
from .assessor import (
    score_vark, score_depth, build_profile, compute_cognitive_gaps,
    VARK_QUESTIONS, DEPTH_QUESTIONS, STRATEGY_USAGE_QUESTIONS,
)
from .scheduler import sm2_update, due_cards, new_cards, schedule_summary
from .planner import build_training_plan, print_plan_summary
from .strategies import STRATEGIES, get_strategy, all_strategies


__all__ = [
    # Models
    "LearningProfile", "Card", "ReviewLog", "TrainingPlan", "CognitiveGap",
    # Assessor
    "score_vark", "score_depth", "build_profile", "compute_cognitive_gaps",
    "VARK_QUESTIONS", "DEPTH_QUESTIONS", "STRATEGY_USAGE_QUESTIONS",
    # Scheduler
    "sm2_update", "due_cards", "new_cards", "schedule_summary",
    # Planner
    "build_training_plan", "print_plan_summary",
    # Strategies
    "STRATEGIES", "get_strategy", "all_strategies",
]