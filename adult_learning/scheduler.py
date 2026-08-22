"""
间隔重复调度器 - SM-2 算法实现
与 Anki/SuperMemo 同源，已被全球数千万用户验证。
"""

from datetime import date, timedelta
from .models import Card, ReviewLog


def sm2_update(card: Card, quality: int) -> ReviewLog:
    """
    SM-2 算法核心（SuperMemo 2, 1985）
    quality: 0-5
      0 = 完全忘记
      1 = 错误，但正确答案看起来熟悉
      2 = 错误，但正确答案很容易记住
      3 = 正确，但有困难
      4 = 正确，犹豫后答对
      5 = 完美，轻松回忆

    参考: https://super-memory.com/english/ol/sm2.htm
    """
    if not 0 <= quality <= 5:
        raise ValueError(f"quality 必须在 0-5 之间，得到 {quality}")

    q = quality

    # Step 1: 更新 EF（ease factor）
    # EF' = EF + (0.1 - (5-q) * (0.08 + (5-q) * 0.02))
    new_ef = card.ease_factor + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    # EF 下限 1.3（Anki 标准）
    new_ef = max(1.3, new_ef)

    # Step 2: 根据 q 和 repetitions 决定新 interval
    if q < 3:
        # 答错：重置 repetitions，interval=1（明天再复习）
        new_repetitions = 0
        new_interval = 1
    else:
        new_repetitions = card.repetitions + 1
        if new_repetitions == 1:
            new_interval = 1
        elif new_repetitions == 2:
            new_interval = 6
        else:
            # 第 N 次之后：interval(n) = interval(n-1) * EF
            new_interval = round(card.interval * new_ef)

    # 更新卡片状态
    today = date.today()
    next_due = today + timedelta(days=new_interval)

    card.ease_factor = new_ef
    card.interval = new_interval
    card.repetitions = new_repetitions
    card.due_date = next_due
    card.last_reviewed = today

    return ReviewLog(
        card_id=card.card_id,
        reviewed_on=today,
        quality=q,
        next_interval=new_interval,
        next_due=next_due,
    )


# ──────────────────────────────────────────────────────────────────────────────
#  批量调度：调度一组卡，按到期顺序返回今天要复习的卡
# ──────────────────────────────────────────────────────────────────────────────

def due_cards(cards: list[Card], on: date = None) -> list[Card]:
    """
    返回到期需要复习的卡片（按 due_date 升序）
    """
    if on is None:
        on = date.today()
    return sorted(
        [c for c in cards if c.due_date <= on],
        key=lambda c: c.due_date,
    )


def new_cards(cards: list[Card]) -> list[Card]:
    """返回从未复习过的新卡"""
    return [c for c in cards if c.repetitions == 0 and c.last_reviewed is None]


# ──────────────────────────────────────────────────────────────────────────────
#  调度统计
# ──────────────────────────────────────────────────────────────────────────────

def schedule_summary(cards: list[Card]) -> dict:
    """返回调度状态的统计信息"""
    today = date.today()
    due = [c for c in cards if c.due_date <= today]
    upcoming_7d = [c for c in cards if today < c.due_date <= today + timedelta(days=7)]
    new = [c for c in cards if c.repetitions == 0]
    mastered = [c for c in cards if c.repetitions >= 5 and c.interval >= 30]

    return {
        "total": len(cards),
        "due_today": len(due),
        "new": len(new),
        "upcoming_7_days": len(upcoming_7d),
        "mastered": len(mastered),
    }