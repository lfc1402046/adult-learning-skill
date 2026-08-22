"""
VARK 量表评分与学习画像生成

实现自 SKILL.md 中的 15 题自测量表（A 组 VARK + B 组认知深度）
"""

from typing import Optional
from .models import LearningProfile, VARK_DIMS
from .strategies import VARK_STRATEGY_MAP, STRATEGIES


# ──────────────────────────────────────────────────────────────────────────────
#  A 组：VARK 信息输入偏好（4 题，来自原 SKILL.md）
# ──────────────────────────────────────────────────────────────────────────────

VARK_QUESTIONS = [
    {
        "id": "A1",
        "dim": "V",
        "text": "与听讲解相比，当看到图表、示意图或视频演示时，我理解得更快，记忆也更清晰",
    },
    {
        "id": "A2",
        "dim": "A",
        "text": "在听播客、音频课程或参与讨论时，我获取的信息比单纯阅读文字更牢靠",
    },
    {
        "id": "A3",
        "dim": "R",
        "text": "通过阅读教材、文章或自己整理文字笔记，我能获得最扎实的掌握感",
    },
    {
        "id": "A4",
        "dim": "K",
        "text": "我需要通过动手操作、实地体验或身体参与，才能真正理解一个概念",
    },
]


# ──────────────────────────────────────────────────────────────────────────────
#  B 组：认知深度维度（11 题，简化版）
# ──────────────────────────────────────────────────────────────────────────────

DEPTH_QUESTIONS = [
    {"id": "B1", "text": "学习新东西时，我会主动建立它和我已有知识之间的联系", "weight": 1},
    {"id": "B2", "text": "我会用「如果...会怎样」的方式主动思考和提问", "weight": 1},
    {"id": "B3", "text": "我经常能在不同场景中发现相似规律", "weight": 1},
    {"id": "B4", "text": "我倾向于把抽象概念转化为具体例子来理解", "weight": 1},
    {"id": "B5", "text": "我会主动向他人解释我学到的东西", "weight": 1},
    {"id": "B6", "text": "我能意识到自己什么时候没理解某个知识点", "weight": 2},  # 元认知权重
    {"id": "B7", "text": "我会定期回顾和反思自己的学习方法", "weight": 2},
    {"id": "B8", "text": "学习时遇到困难，我会主动调整策略而不是放弃", "weight": 2},
    {"id": "B9", "text": "我会在学完后主动给自己设计测验检验效果", "weight": 2},
    {"id": "B10", "text": "我能区分「看懂了」和「能复述出来」的差别", "weight": 2},
    {"id": "B11", "text": "我能说清楚自己正在用什么方法学习，为什么用", "weight": 2},
]


# ──────────────────────────────────────────────────────────────────────────────
#  7 大策略当前使用频率自评（用于认知差分析）
# ──────────────────────────────────────────────────────────────────────────────

STRATEGY_USAGE_QUESTIONS = [
    {"id": "U1", "strategy_id": "retrieval", "text": "提取练习（合上书回忆/自我提问）我每周用几次？"},
    {"id": "U2", "strategy_id": "spacing", "text": "间隔重复（不同时间间隔复习）我每周用几次？"},
    {"id": "U3", "strategy_id": "interleaving", "text": "交错学习（混着练相似题）我每周用几次？"},
    {"id": "U4", "strategy_id": "dual_coding", "text": "双重编码（图+文一起记）我每周用几次？"},
    {"id": "U5", "strategy_id": "generation", "text": "生成效应（自己总结/教别人）我每周用几次？"},
    {"id": "U6", "strategy_id": "self_explanation", "text": "自我解释（追问为什么）我每周用几次？"},
    {"id": "U7", "strategy_id": "metacognition", "text": "元认知监控（计划/监控/复盘）我每周用几次？"},
]


# ──────────────────────────────────────────────────────────────────────────────
#  评分函数
# ──────────────────────────────────────────────────────────────────────────────

def score_vark(answers: dict) -> dict:
    """
    评分 VARK 量表
    answers: {"A1": 4, "A2": 3, ...}  # 1-5 分

    Returns: {"V": score_V, "A": score_A, "R": score_R, "K": score_K}
    """
    scores = {dim: 0 for dim in VARK_DIMS}
    for q in VARK_QUESTIONS:
        qid = q["id"]
        if qid in answers:
            score = answers[qid]
            if 1 <= score <= 5:
                scores[q["dim"]] += score
    return scores


def score_depth(answers: dict) -> int:
    """
    评分认知深度量表（B 组）
    Returns: 总加权分（0-65）
    """
    total = 0
    for q in DEPTH_QUESTIONS:
        qid = q["id"]
        if qid in answers:
            score = answers[qid]
            if 1 <= score <= 5:
                total += score * q["weight"]
    return total


def build_profile(vark_answers: dict, depth_answers: Optional[dict] = None) -> LearningProfile:
    """
    生成完整学习画像
    """
    vark_scores = score_vark(vark_answers)
    max_score = max(vark_scores.values()) or 1

    # 优势维度：得分 ≥ 80% 最高分
    dominant = [d for d in VARK_DIMS if vark_scores[d] >= max_score * 0.8]

    # 次优势维度：60%-80%
    secondary = [d for d in VARK_DIMS if max_score * 0.6 <= vark_scores[d] < max_score * 0.8]

    # 推荐策略：合并各优势维度的推荐策略，按去重顺序
    recommended = []
    seen = set()
    for dim in dominant + secondary:
        for sid in VARK_STRATEGY_MAP.get(dim, []):
            if sid not in seen:
                seen.add(sid)
                recommended.append(sid)

    # 至少保证 3 个基础策略
    for must in ["retrieval", "spacing", "metacognition"]:
        if must not in recommended:
            recommended.insert(0, must)

    return LearningProfile(
        vark_scores=vark_scores,
        dominant=dominant,
        secondary=secondary,
        recommended_strategies=recommended,
    )


# ──────────────────────────────────────────────────────────────────────────────
#  认知差分析
# ──────────────────────────────────────────────────────────────────────────────

def compute_cognitive_gaps(usage_answers: dict) -> list:
    """
    计算 7 大策略的认知差
    usage_answers: {"U1": 2, "U2": 1, ...}  # 1-5 分（每周使用频率）
    """
    from .models import CognitiveGap

    gaps = []
    target_freq = 4  # 理想使用频率（每周 4 次以上）
    for q in STRATEGY_USAGE_QUESTIONS:
        qid = q["id"]
        if qid in usage_answers:
            current = usage_answers[qid]
            sid = q["strategy_id"]
            strategy_name = STRATEGIES[sid]["name"]
            gap = target_freq - current
            gaps.append(CognitiveGap(
                strategy_id=sid,
                strategy_name=strategy_name,
                current_freq=current,
                target_freq=target_freq,
                gap=gap,
            ))
    # 按差距降序
    return sorted(gaps, key=lambda g: -g.gap)


# ──────────────────────────────────────────────────────────────────────────────
#  导出题目（供 CLI 用）
# ──────────────────────────────────────────────────────────────────────────────

def all_questions() -> list:
    return VARK_QUESTIONS + DEPTH_QUESTIONS + STRATEGY_USAGE_QUESTIONS