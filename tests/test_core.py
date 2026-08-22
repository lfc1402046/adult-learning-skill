"""
adult_learning 包测试
无需 pytest，标准 unittest
"""

import unittest
from datetime import date, timedelta
from adult_learning.models import Card
from adult_learning.assessor import (
    score_vark, score_depth, build_profile, compute_cognitive_gaps,
)
from adult_learning.scheduler import sm2_update, due_cards, schedule_summary
from adult_learning.planner import build_training_plan


class TestAssessor(unittest.TestCase):
    def test_score_vark_basic(self):
        scores = score_vark({"A1": 5, "A2": 5, "A3": 5, "A4": 5})
        self.assertEqual(scores, {"V": 5, "A": 5, "R": 5, "K": 5})

    def test_score_vark_skips_invalid(self):
        scores = score_vark({"A1": 5, "A2": 99, "A3": -1, "A4": 3})
        # A2, A3 越界应被忽略
        self.assertEqual(scores, {"V": 5, "A": 0, "R": 0, "K": 3})

    def test_build_profile_dominant(self):
        profile = build_profile({"A1": 4, "A2": 2, "A3": 5, "A4": 1})
        # R=5 是 dominant，V=4 是 secondary
        self.assertIn("R", profile.dominant)
        self.assertEqual(set(profile.vark_scores.keys()), {"V", "A", "R", "K"})
        self.assertGreater(len(profile.recommended_strategies), 0)

    def test_cognitive_gap_priority(self):
        gaps = compute_cognitive_gaps({
            "U1": 1, "U2": 5, "U3": 3, "U4": 2, "U5": 4, "U6": 5, "U7": 5,
        })
        # 至少有一个 gap ≥ 3
        self.assertTrue(any(g.priority == "高" for g in gaps))


class TestScheduler(unittest.TestCase):
    def test_sm2_first_correct_answer(self):
        card = Card(card_id="c1", front="Q", back="A")
        log = sm2_update(card, quality=4)
        # 第一次答对：interval=1
        self.assertEqual(card.interval, 1)
        self.assertEqual(card.repetitions, 1)
        # q=4 时 EF 略微上升（≥ 2.5），q=5 时明显上升
        self.assertGreaterEqual(card.ease_factor, 2.5)

    def test_sm2_wrong_resets(self):
        card = Card(card_id="c1", front="Q", back="A")
        sm2_update(card, quality=4)
        sm2_update(card, quality=4)  # 第二次答对：interval=6
        self.assertEqual(card.interval, 6)
        sm2_update(card, quality=0)  # 答错：重置
        self.assertEqual(card.repetitions, 0)
        self.assertEqual(card.interval, 1)

    def test_sm2_ef_floor(self):
        card = Card(card_id="c1", front="Q", back="A")
        # 连续答 0 分，EF 应下降到下限 1.3
        for _ in range(10):
            sm2_update(card, quality=0)
        self.assertGreaterEqual(card.ease_factor, 1.3)

    def test_due_cards(self):
        today = date.today()
        c1 = Card(card_id="c1", front="Q1", back="A1", due_date=today - timedelta(days=1))
        c2 = Card(card_id="c2", front="Q2", back="A2", due_date=today + timedelta(days=5))
        due = due_cards([c1, c2])
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0].card_id, "c1")


class TestPlanner(unittest.TestCase):
    def test_build_plan_basic(self):
        profile = build_profile({"A1": 4, "A2": 2, "A3": 5, "A4": 1})
        gaps = compute_cognitive_gaps({
            "U1": 1, "U2": 2, "U3": 1, "U4": 3, "U5": 2, "U6": 1, "U7": 2,
        })
        plan = build_training_plan(profile, duration_days=21, daily_minutes=20, gaps=gaps)
        self.assertGreater(len(plan.phases), 2)
        self.assertIn("week", plan.phases[0])
        self.assertIn("focus", plan.phases[0])
        # Week 1 必须有基础建立
        self.assertIn("基础建立", plan.phases[0]["focus"])


if __name__ == "__main__":
    unittest.main(verbosity=2)