"""
7 大实证高效学习策略知识库
来自《SKILL.md》原文档，每个策略包含：定义、科学依据、具体方法、工具推荐
"""

STRATEGIES = {
    "retrieval": {
        "id": "retrieval",
        "name": "提取练习（Retrieval Practice）",
        "definition": "主动从记忆中回想信息，而非被动重读或再认。",
        "evidence": "主动提取过程比被动重读更能强化神经连接；阿加瓦尔实验证实定期低风险评估显著提升长期记忆。",
        "methods": [
            "闭卷回忆法：合上书，白纸默写知识框架",
            "自我提问法：用 What/Why/How/So what 提问",
            "三分钟闭眼过电影",
            "低风险测验：填空题、简答题自测",
        ],
        "tools": ["Anki", "纸质抽认卡", "白纸草稿本"],
        "applies_to": ["K", "R"],  # 偏好读写 + 动手的人
    },
    "spacing": {
        "id": "spacing",
        "name": "间隔重复（Spaced Repetition）",
        "definition": "在不同时间间隔战略性复习，对抗遗忘曲线。",
        "evidence": "艾宾浩斯遗忘曲线呈指数级衰退；适度困难促进更深层次编码；睡眠中巩固长期记忆。",
        "methods": [
            "初期：第 1、3、7 天复习",
            "中期：每隔 1 周、2 周复习",
            "长期：每隔 1 个月复习",
            "用 Anki/SuperMemo 自动调度",
        ],
        "tools": ["Anki", "SuperMemo", "Todoist"],
        "applies_to": ["*"],
    },
    "interleaving": {
        "id": "interleaving",
        "name": "交错学习（Interleaving）",
        "definition": "交替练习相似但不完全相同的概念或技能类型。",
        "evidence": "当下感觉更费力，但长期效果显著；强化辨别与选择正确策略的能力。",
        "methods": [
            "易混淆的概念混着练（公式、时态、画家风格）",
            "每次练习变换题型，而非连续重复同一题型",
            "先通过直接教学建立初步基础再交错",
        ],
        "tools": ["Anki（标签分组）", "错题本（按类型交叉）"],
        "applies_to": ["*"],
    },
    "dual_coding": {
        "id": "dual_coding",
        "name": "双重编码（Dual Coding）",
        "definition": "同时使用心理意象（视觉图像）和语言信息编码信息。",
        "evidence": "艾伦·派维奥（1971）双重编码理论证实图文结合形成两个记忆通道。",
        "methods": [
            "为抽象概念构建生动比喻图像",
            "为单词、历史事件创建心理图像",
            "使用图文并茂的学习材料",
        ],
        "tools": ["思维导图", "手绘笔记", "Miro/FigJam"],
        "applies_to": ["V"],
    },
    "generation": {
        "id": "generation",
        "name": "生成效应（Generation Effect）",
        "definition": "主动生成或创造信息的记忆效果显著优于被动接受。",
        "evidence": "生成比阅读产生更深层的语义加工；费曼技巧是其经典应用。",
        "methods": [
            "用自己的话总结（不照抄）",
            "向他人传授（费曼技巧）",
            "构建联系：新知识与个人经验、其他知识的关联",
            "创造性产出：编写故事、凭记忆画思维导图",
        ],
        "tools": ["Notion/Obsidian", "AI 对话工具", "博客/公众号"],
        "applies_to": ["R", "A"],
    },
    "self_explanation": {
        "id": "self_explanation",
        "name": "自我解释（Self-Explanation）",
        "definition": "通过自我提问和解释澄清概念、建立联系、发现知识盲点。",
        "evidence": "主动解释产生的精细化加工比被动阅读带来更好的迁移能力。",
        "methods": [
            "追问原因链条：连续追问「为什么会这样？」",
            "假装教导他人：暴露理解薄弱环节",
            "结合 SQ3R 法在「提问」「复述」环节融入",
        ],
        "tools": ["学习日志", "AI 对话工具", "博客"],
        "applies_to": ["A", "R"],
    },
    "metacognition": {
        "id": "metacognition",
        "name": "元认知监控（Metacognition）",
        "definition": "对自身认知过程的认知、计划、监控与评价。",
        "evidence": "元认知能力强的人学习效率显著更高；PDCA 循环是其核心框架。",
        "methods": [
            "计划期：动机溯源、策略选择、最小化拆解",
            "监控期：注意力走神记录、进度追踪",
            "评价期：复盘反思、策略调整",
            "日常 PDCA 循环",
        ],
        "tools": ["Notion/Obsidian", "复盘模板", "番茄钟"],
        "applies_to": ["*"],
    },
}


# 策略推荐映射：VARK 维度 → 推荐策略
# （来自原 SKILL.md 第二阶段策略推荐）
VARK_STRATEGY_MAP = {
    "V": ["dual_coding", "metacognition", "interleaving"],
    "A": ["self_explanation", "generation", "metacognition"],
    "R": ["generation", "self_explanation", "retrieval"],
    "K": ["retrieval", "interleaving", "spacing"],
}


def get_strategy(strategy_id: str) -> dict:
    """根据 ID 获取策略"""
    return STRATEGIES.get(strategy_id, {})


def all_strategies() -> list[dict]:
    """返回所有策略的列表"""
    return list(STRATEGIES.values())