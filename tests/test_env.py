# -*- coding: utf-8 -*-
"""Unit tests for the LeekWars RL environment."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Dict

import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from leek_env import LeekWarsEnvironment  # noqa: E402


SIMPLE_BOT = """
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
if (enemy != null) {
    me.moveToward(enemy, 3)
    me.useWeapon(enemy)
}
"""


class TestLeekWarsEnvironment(unittest.TestCase):
    def setUp(self) -> None:
        self.env = LeekWarsEnvironment(enable_external_engine=False, default_seed=42)

    def test_environment_initialization(self) -> None:
        self.assertIsNotNone(self.env)
        observation = self.env.get_observation_space()
        self.assertIn("agent", observation)
        action_space = self.env.get_action_space()
        self.assertIn("move", action_space)

    def test_run_fight_returns_metadata(self) -> None:
        result = self.env.run_fight(SIMPLE_BOT, SIMPLE_BOT)
        self.assertIn("winner", result)
        self.assertIn("metadata", result)
        self.assertIn("detailed_log", result)
        log = result["detailed_log"]
        self.assertIn("rounds", log)
        self.assertGreater(len(log["rounds"]), 0)

    def test_reward_calculation(self) -> None:
        result = self.env.run_fight(SIMPLE_BOT, SIMPLE_BOT)
        reward = self.env.calculate_reward(result, agent_name="Bot1")
        self.assertIsInstance(reward, float)

    def test_log_export(self) -> None:
        result = self.env.run_fight(SIMPLE_BOT, SIMPLE_BOT)
        with tempfile.TemporaryDirectory() as tmpdir:
            path = self.env.export_battle_log(result, tmpdir)
            self.assertTrue(Path(path).exists())
            payload = json.loads(Path(path).read_text(encoding="utf-8"))
            self.assertEqual(payload["battle_id"], result["battle_id"])


if __name__ == "__main__":
    unittest.main()
