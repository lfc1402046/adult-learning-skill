"""
数据模型：学习者、抽认卡、复习记录、画像
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional


# ──────────────────────────────────────────────────────────────────────────────
#  VARK 维度（视觉/听觉/读写/动手）
# ──────────────────────────────────────────────────────────────────────────────

VARK_DIMS = ("V", "A", "R", "K")  # Visual, Auditory, Read/Write, Kinesthetic


# ──────────────────────────────────────────────────────────────────────────────
#  学习画像
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class LearningProfile:
    """用户学习画像：VARK 四维倾向 + 推荐策略组合"""
    vark_scores: dict          # {"V": 12, "A": 8, "R": 15, "K": 5}
    dominant: list             # 优势维度（>= 80% of max）
    secondary: list            # 次优势维度
    recommended_strategies: list  # 推荐的高效学习策略 ID

    def summary(self) -> str:
        """生成可读的画像摘要"""
        max_score = max(self.vark_scores.values()) or 1
        lines = ["【学习画像】"]
        for dim in VARK_DIMS:
            score = self.vark_scores[dim]
            bar = "█" * int(score / max_score * 10)
            label = {"V": "视觉", "A": "听觉", "R": "读写", "K": "动手"}[dim]
            lines.append(f"  {dim}({label}) {score:2d}  {bar}")
        lines.append(f"\n优势维度: {', '.join(self.dominant)}")
        lines.append(f"次优势维度: {', '.join(self.secondary)}")
        lines.append(f"推荐策略: {', '.join(self.recommended_strategies)}")
        return "\n".join(lines)


# ──────────────────────────────────────────────────────────────────────────────
#  抽认卡 + SM-2 调度（Anki 算法）
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class Card:
    """抽认卡（Anki 风格）"""
    card_id: str
    front: str                 # 问题面
    back: str                  # 答案面
    # SM-2 状态
    ease_factor: float = 2.5   # 难度系数（EF），越小越难
    interval: int = 0          # 当前间隔（天）
    repetitions: int = 0       # 连续答对次数
    due_date: date = field(default_factory=date.today)
    last_reviewed: Optional[date] = None


@dataclass
class ReviewLog:
    """一次复习记录"""
    card_id: str
    reviewed_on: date
    quality: int               # 0-5: 0=完全忘记 5=轻松回忆
    next_interval: int         # 下次复习间隔（天）
    next_due: date


# ──────────────────────────────────────────────────────────────────────────────
#  训练计划
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class TrainingPlan:
    """个性化训练计划"""
    duration_days: int
    daily_minutes: int
    phases: list               # [{"week": 1, "focus": "...", "tasks": [...]}]

    def to_markdown(self) -> str:
        lines = [f"# 训练计划（{self.duration_days} 天，每天 {self.daily_minutes} 分钟）\n"]
        for phase in self.phases:
            lines.append(f"## 第 {phase['week']} 周 · {phase['focus']}")
            for task in phase["tasks"]:
                lines.append(f"- {task}")
            lines.append("")
        return "\n".join(lines)


# ──────────────────────────────────────────────────────────────────────────────
#  认知差分析
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class CognitiveGap:
    """当前习惯 vs 理想策略的差距"""
    strategy_id: str
    strategy_name: str
    current_freq: int          # 1-5
    target_freq: int           # 1-5
    gap: int                   # target - current

    @property
    def priority(self) -> str:
        if self.gap >= 3:
            return "高"
        if self.gap >= 2:
            return "中"
        return "低"