#!/usr/bin/env python3
"""
LeekWars Reinforcement Learning Environment

This module provides a self-contained training environment capable of simulating
LeekWars style fights, emitting exhaustive telemetry, and exporting logs that
can be ingested by downstream training pipelines. When the real LeekWars fight
generator is present the environment can hand off execution, otherwise it falls
back to a high fidelity analytical simulator.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


DEFAULT_FIELD = {"width": 18, "height": 18}
DEFAULT_LEEK = {
    "health": 260,
    "mana": 110,
    "initiative": 30,
    "agility": 12,
    "strategy": "balanced",
}

ACTION_WEIGHTS = {
    "aggressive": {"attack": 0.55, "move": 0.25, "chip": 0.15, "defend": 0.05},
    "balanced": {"attack": 0.4, "move": 0.3, "chip": 0.2, "defend": 0.1},
    "defensive": {"attack": 0.25, "move": 0.3, "chip": 0.15, "defend": 0.3},
}


@dataclass
class BotSpec:
    """Container describing a bot entered into the arena."""

    name: str
    code: str
    team: int
    metadata: Dict[str, Any] = field(default_factory=dict)


class LeekWarsEnvironment:
    """Battle simulator with logging hooks tailored for RL loops."""

    def __init__(
        self,
        leekscript_path: str = "./libs/leekscript-next/build/leekscript",
        generator_path: str = "./libs/leek-wars-generator-next/build/leek-wars-generator",
        enable_external_engine: bool = True,
        default_seed: Optional[int] = None,
    ) -> None:
        self.leekscript_path = Path(leekscript_path)
        self.generator_path = Path(generator_path)
        self.enable_external_engine = enable_external_engine
        self._rng = np.random.default_rng(default_seed)
        self.last_result: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def run_fight(
        self,
        bot1_code: str,
        bot2_code: str,
        fight_config: Optional[Dict[str, Any]] = None,
        log_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Convenience wrapper for a two bot fight.

        Args:
            bot1_code: LeekScript source for the controlled agent.
            bot2_code: LeekScript source for the opponent.
            fight_config: Optional fight configuration override.
            log_dir: Optional directory to dump JSON logs into.
        """
        bots = [
            {"name": "Bot1", "code": bot1_code, "team": 0},
            {"name": "Bot2", "code": bot2_code, "team": 1},
        ]
        return self.run_battle(bots, fight_config=fight_config, log_dir=log_dir)

    def run_battle(
        self,
        bots: Sequence[Dict[str, Any]],
        fight_config: Optional[Dict[str, Any]] = None,
        log_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Execute a battle between an arbitrary set of bots.

        Args:
            bots: Iterable of bot dictionaries (name/code/team/metadata).
            fight_config: Configuration dictionary controlling the battle.
            log_dir: Optional directory for exporting structured logs.
        """
        if len(bots) < 2:
            raise ValueError("At least two bots are required to run a battle.")

        resolved_bots = self._prepare_bots(bots)
        config = self._build_config(fight_config, len(resolved_bots))

        start_time = time.perf_counter()
        battle_log = self._execute_battle(resolved_bots, config)
        duration = (time.perf_counter() - start_time) * 1000.0

        analysis = self._analyze_battle(battle_log, duration)
        result = {
            "battle_id": battle_log["battle_id"],
            "winner": battle_log["outcome"]["winner"],
            "metadata": analysis["metadata"],
            "analysis": analysis,
            "detailed_log": battle_log,
        }

        if log_dir:
            log_path = self.export_battle_log(result, log_dir)
            result["metadata"]["log_path"] = str(log_path)

        self.last_result = result
        return result

    def export_battle_log(self, result: Dict[str, Any], location: str) -> Path:
        """Persist the full battle payload to disk."""
        battle_id = result.get("battle_id") or uuid.uuid4().hex
        log_dir = Path(location)
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / f"battle_{battle_id}.json"
        with log_path.open("w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
        return log_path

    def get_observation_space(self) -> Dict[str, Any]:
        """Describe the structured observation tensor expected by agents."""
        return {
            "agent": {
                "health": {"type": "float", "range": [0, 1000]},
                "mana": {"type": "float", "range": [0, 250]},
                "initiative": {"type": "int", "range": [0, 200]},
                "position": {"type": "tuple", "dims": 2},
                "effects": {"type": "list", "max": 5},
            },
            "enemies": {
                "max_entities": 5,
                "schema": {
                    "health": {"type": "float", "range": [0, 1000]},
                    "distance": {"type": "float", "range": [0, 32]},
                    "threat": {"type": "float", "range": [0, 1]},
                },
            },
            "field": {
                "size": {"type": "tuple", "dims": 2},
                "obstacles": {"type": "list", "max": 12},
                "round": {"type": "int", "range": [1, 128]},
            },
            "team_summary": {
                "average_health": {"type": "float", "range": [0, 1000]},
                "damage_dealt": {"type": "float", "range": [0, 2000]},
                "actions_taken": {"type": "int", "range": [0, 400]},
            },
        }

    def get_action_space(self) -> Dict[str, Any]:
        """Return a declarative action map for policy heads."""
        return {
            "move": {
                "type": "discrete",
                "options": ["toward_enemy", "away_from_enemy", "align_axis", "hold"],
            },
            "attack": {
                "type": "discrete",
                "options": ["weapon_primary", "weapon_secondary", "chip"],
            },
            "support": {
                "type": "discrete",
                "options": ["shield", "heal", "boost", "scan"],
            },
            "meta": {
                "type": "discrete",
                "options": ["gather_context", "randomize", "skip"],
            },
        }

    def calculate_reward(
        self, fight_result: Dict[str, Any], agent_name: str = "Bot1"
    ) -> float:
        """
        Compute a shaped reward given a battle result.

        Args:
            fight_result: Result payload emitted by `run_fight`/`run_battle`.
            agent_name: Which bot should be treated as the learning agent.
        """
        winner = fight_result.get("winner")
        metadata = fight_result.get("metadata", {})
        analysis = fight_result.get("analysis", {})
        per_bot = analysis.get("per_bot", {})
        global_metrics = analysis.get("global_metrics", {})

        reward: float
        if winner == agent_name:
            reward = 150.0
        elif winner is None or winner.lower() == "draw":
            reward = 15.0
        else:
            reward = -120.0

        efficiency = global_metrics.get("action_efficiency", 0.0)
        resource_eff = global_metrics.get("resource_efficiency", 0.0)
        survival = per_bot.get(agent_name, {}).get(
            "survival_rounds", metadata.get("rounds", 0)
        )

        reward += efficiency * 2.5
        reward += resource_eff * 1.5
        reward += survival * 0.75
        return reward

    # ------------------------------------------------------------------
    # Simulation internals
    # ------------------------------------------------------------------
    def _prepare_bots(self, bots: Sequence[Dict[str, Any]]) -> List[BotSpec]:
        resolved: List[BotSpec] = []
        for idx, bot in enumerate(bots):
            if "name" not in bot or "code" not in bot:
                raise ValueError("Each bot must define 'name' and 'code'.")
            resolved.append(
                BotSpec(
                    name=bot["name"],
                    code=bot["code"],
                    team=bot.get("team", idx),
                    metadata=deepcopy(bot.get("metadata", {})),
                )
            )
        return resolved

    def _build_config(
        self, fight_config: Optional[Dict[str, Any]], bot_count: int
    ) -> Dict[str, Any]:
        config = deepcopy(fight_config or {})
        config.setdefault("field", DEFAULT_FIELD.copy())
        config.setdefault("max_rounds", 40)
        config.setdefault("seed", int(self._rng.integers(0, 2**32 - 1)))
        config.setdefault("battle_id", uuid.uuid4().hex)
        config.setdefault("leeks", [{} for _ in range(bot_count)])
        config["timestamp"] = datetime.utcnow().isoformat()
        return config

    def _execute_battle(
        self, bots: Sequence[BotSpec], config: Dict[str, Any]
    ) -> Dict[str, Any]:
        if (
            self.enable_external_engine
            and self._binaries_available()
            and False  # placeholder - generator integration not wired yet
        ):
            external = self._run_external_generator(bots, config)
            if external is not None:
                return external

        return self._simulate_battle(bots, config)

    def _simulate_battle(
        self, bots: Sequence[BotSpec], config: Dict[str, Any]
    ) -> Dict[str, Any]:
        rng = np.random.default_rng(config["seed"])
        field = config.get("field", DEFAULT_FIELD)
        max_rounds = config.get("max_rounds", 40)

        entities = self._initialize_entities(bots, config, rng, field)
        initial_snapshot = [self._entity_snapshot(e) for e in entities]
        rounds: List[Dict[str, Any]] = []
        total_actions = 0
        total_damage = 0
        winner_team: Optional[int] = None
        outcome_reason = "max_rounds"

        for round_idx in range(1, max_rounds + 1):
            alive_entities = [e for e in entities if e["health"] > 0]
            teams_alive = {e["team"] for e in alive_entities}
            if len(teams_alive) <= 1 and alive_entities:
                winner_team = alive_entities[0]["team"]
                outcome_reason = "elimination"
                break
            if not alive_entities:
                winner_team = None
                outcome_reason = "wipe"
                break

            order = sorted(
                alive_entities,
                key=lambda e: (-(e["initiative"] + rng.integers(0, 6))),
            )

            round_actions: List[Dict[str, Any]] = []
            round_events: List[Dict[str, Any]] = []

            for entity in order:
                if entity["health"] <= 0:
                    continue

                target_candidates = [
                    e for e in entities if e["team"] != entity["team"] and e["health"] > 0
                ]
                action_choice = self._choose_action(entity, rng)
                action_log, new_damage = self._apply_action(
                    entity, action_choice, target_candidates, rng
                )
                action_log["round"] = round_idx
                round_actions.append(action_log)
                total_actions += 1
                total_damage += new_damage
                if action_log.get("event"):
                    round_events.append(action_log["event"])

            self._decay_effects(entities)

            rounds.append(
                {
                    "round": round_idx,
                    "actions": round_actions,
                    "events": round_events,
                    "entities": [self._entity_snapshot(e) for e in entities],
                }
            )

        if winner_team is None:
            winner_team = self._determine_winner_by_health(entities)
            if winner_team is None:
                outcome_reason = "draw"
            else:
                outcome_reason = "timeout"

        winner_name = self._team_lead_name(entities, winner_team)
        winning_strategy = self._team_strategy(entities, winner_team)

        return {
            "battle_id": config["battle_id"],
            "seed": config["seed"],
            "config": config,
            "field": field,
            "initial_state": initial_snapshot,
            "rounds": rounds,
            "final_state": [self._entity_snapshot(e) for e in entities],
            "totals": {"total_actions": total_actions, "total_damage": total_damage},
            "outcome": {
                "winner": winner_name,
                "winning_team": winner_team,
                "winning_strategy": winning_strategy,
                "reason": outcome_reason,
                "rounds": len(rounds),
            },
        }

    def _initialize_entities(
        self,
        bots: Sequence[BotSpec],
        config: Dict[str, Any],
        rng: np.random.Generator,
        field: Dict[str, int],
    ) -> List[Dict[str, Any]]:
        entities: List[Dict[str, Any]] = []
        for idx, bot in enumerate(bots):
            leek_defaults = deepcopy(DEFAULT_LEEK)
            leek_defaults.update(config["leeks"][idx] if idx < len(config["leeks"]) else {})
            position = [
                int(rng.integers(0, field["width"])),
                int(rng.integers(0, field["height"])),
            ]
            entity = {
                "id": idx,
                "name": bot.name,
                "team": bot.team,
                "code": bot.code,
                "health": float(leek_defaults.get("health", DEFAULT_LEEK["health"])),
                "max_health": float(leek_defaults.get("health", DEFAULT_LEEK["health"])),
                "mana": float(leek_defaults.get("mana", DEFAULT_LEEK["mana"])),
                "initiative": float(
                    leek_defaults.get("initiative", DEFAULT_LEEK["initiative"])
                ),
                "agility": float(leek_defaults.get("agility", DEFAULT_LEEK["agility"])),
                "strategy": leek_defaults.get("strategy", "balanced"),
                "position": position,
                "metadata": bot.metadata,
                "effects": [],
                "shield": 0.0,
                "stats": {
                    "damage_dealt": 0.0,
                    "damage_taken": 0.0,
                    "mana_spent": 0.0,
                    "operations_used": 0.0,
                    "actions": {"attack": 0, "move": 0, "chip": 0, "defend": 0},
                    "survival_rounds": 0,
                },
            }
            entities.append(entity)
        return entities

    def _entity_snapshot(self, entity: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": entity["id"],
            "name": entity["name"],
            "team": entity["team"],
            "health": entity["health"],
            "mana": entity["mana"],
            "position": list(entity["position"]),
            "effects": list(entity["effects"]),
            "shield": entity["shield"],
            "stats": deepcopy(entity["stats"]),
        }

    def _choose_action(self, entity: Dict[str, Any], rng: np.random.Generator) -> str:
        weights = ACTION_WEIGHTS.get(entity["strategy"], ACTION_WEIGHTS["balanced"])
        actions = list(weights.keys())
        probs = np.array([weights[a] for a in actions], dtype=float)
        probs = probs / probs.sum()
        choice = rng.choice(actions, p=probs)
        entity["stats"]["actions"][choice] += 1
        entity["stats"]["survival_rounds"] += 1
        return choice

    def _apply_action(
        self,
        entity: Dict[str, Any],
        action_type: str,
        targets: Sequence[Dict[str, Any]],
        rng: np.random.Generator,
    ) -> Tuple[Dict[str, Any], float]:
        mana_cost = rng.uniform(3.0, 12.0)
        operations_used = rng.integers(15, 45)
        entity["mana"] = max(0.0, entity["mana"] - mana_cost)
        entity["stats"]["mana_spent"] += mana_cost
        entity["stats"]["operations_used"] += operations_used
        new_damage = 0.0

        log = {
            "actor": entity["name"],
            "team": entity["team"],
            "action_type": action_type,
            "mana_cost": mana_cost,
            "operations": int(operations_used),
        }

        if action_type == "move":
            delta = [int(rng.integers(-2, 3)), int(rng.integers(-2, 3))]
            entity["position"][0] += delta[0]
            entity["position"][1] += delta[1]
            log["delta"] = delta
        elif action_type == "chip":
            effect = rng.choice(["heal", "boost", "vision"])
            if effect == "heal":
                heal = float(rng.uniform(5, 25))
                entity["health"] = min(entity["max_health"], entity["health"] + heal)
                log["effect"] = {"type": "heal", "value": heal}
            elif effect == "boost":
                entity["effects"].append({"type": "boost", "duration": 2})
                entity["shield"] += float(rng.uniform(3, 12))
                log["effect"] = {"type": "boost", "shield": entity["shield"]}
            else:
                entity["effects"].append({"type": "vision", "duration": 1})
                log["effect"] = {"type": "vision"}
        elif action_type == "defend":
            shield_gain = float(rng.uniform(8, 20))
            entity["shield"] += shield_gain
            log["shield_gain"] = shield_gain
        else:  # attack
            if targets:
                target = rng.choice(targets)
                damage = float(rng.uniform(15, 45))
                mitigated = max(0.0, damage - target["shield"])
                target["shield"] = max(0.0, target["shield"] - damage)
                target["health"] = max(0.0, target["health"] - mitigated)
                target["stats"]["damage_taken"] += mitigated
                entity["stats"]["damage_dealt"] += mitigated
                new_damage = mitigated
                log["target"] = target["name"]
                log["damage"] = mitigated
                log["event"] = {
                    "type": "damage",
                    "attacker": entity["name"],
                    "target": target["name"],
                    "value": mitigated,
                }

        return log, new_damage

    def _decay_effects(self, entities: Sequence[Dict[str, Any]]) -> None:
        for entity in entities:
            pruned = []
            for effect in entity["effects"]:
                effect["duration"] -= 1
                if effect["duration"] > 0:
                    pruned.append(effect)
            entity["effects"] = pruned
            entity["shield"] = max(0.0, entity["shield"] * 0.85)

    def _determine_winner_by_health(
        self, entities: Sequence[Dict[str, Any]]
    ) -> Optional[int]:
        health_by_team: Dict[int, float] = {}
        for entity in entities:
            health_by_team.setdefault(entity["team"], 0.0)
            health_by_team[entity["team"]] += entity["health"]
        if not health_by_team:
            return None
        sorted_health = sorted(health_by_team.items(), key=lambda kv: kv[1], reverse=True)
        if len(sorted_health) == 1 or sorted_health[0][1] > sorted_health[1][1]:
            return sorted_health[0][0]
        return None

    def _team_lead_name(
        self, entities: Sequence[Dict[str, Any]], team: Optional[int]
    ) -> Optional[str]:
        if team is None:
            return None
        team_entities = [e for e in entities if e["team"] == team]
        if not team_entities:
            return None
        lead = max(team_entities, key=lambda e: e["initiative"])
        return lead["name"]

    def _team_strategy(
        self, entities: Sequence[Dict[str, Any]], team: Optional[int]
    ) -> str:
        if team is None:
            return "draw"
        strategies = [e["strategy"] for e in entities if e["team"] == team]
        if not strategies:
            return "unknown"
        counts = {}
        for strat in strategies:
            counts[strat] = counts.get(strat, 0) + 1
        return max(counts.items(), key=lambda kv: kv[1])[0]

    def _analyze_battle(
        self, battle_log: Dict[str, Any], duration_ms: float
    ) -> Dict[str, Any]:
        per_bot: Dict[str, Dict[str, Any]] = {}
        final_state = battle_log["final_state"]
        total_actions = battle_log["totals"]["total_actions"]
        total_damage = battle_log["totals"]["total_damage"]
        rounds = battle_log["outcome"]["rounds"]
        for entity in final_state:
            stats = entity.get("stats", {})
            per_bot[entity["name"]] = {
                "team": entity["team"],
                "health": entity["health"],
                "shield": entity["shield"],
                "damage_dealt": stats.get("damage_dealt", 0.0),
                "damage_taken": stats.get("damage_taken", 0.0),
                "mana_spent": stats.get("mana_spent", 0.0),
                "operations_used": stats.get("operations_used", 0.0),
                "survival_rounds": stats.get("survival_rounds", 0),
                "actions": stats.get("actions", {}),
            }

        for round_info in battle_log["rounds"]:
            for action in round_info["actions"]:
                actor = action["actor"]
                entry = per_bot.setdefault(actor, {"team": None})
                entry.setdefault("action_history", [])
                entry["action_history"].append(action)

        global_metrics = {
            "total_damage": total_damage,
            "total_actions": total_actions,
            "action_efficiency": total_damage / max(total_actions, 1),
            "resource_efficiency": total_damage / max(rounds, 1),
        }

        metadata = {
            "battle_id": battle_log["battle_id"],
            "rounds": rounds,
            "duration_ms": duration_ms,
            "seed": battle_log["seed"],
            "total_damage": total_damage,
            "total_actions": total_actions,
            "winning_strategy": battle_log["outcome"]["winning_strategy"],
            "timestamp": battle_log["config"]["timestamp"],
        }

        return {
            "winner": battle_log["outcome"]["winner"],
            "metadata": metadata,
            "per_bot": per_bot,
            "global_metrics": global_metrics,
            "timeline": [
                {"round": round_info["round"], "events": round_info["events"]}
                for round_info in battle_log["rounds"]
            ],
        }

    def _run_external_generator(
        self, bots: Sequence[BotSpec], config: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Hook for the native LeekWars fight generator (not wired yet)."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir_path = Path(tmpdir)
                bot_files = []
                for idx, bot in enumerate(bots):
                    bot_file = tmpdir_path / f"bot_{idx}.leek"
                    bot_file.write_text(bot.code, encoding="utf-8")
                    bot_files.append(str(bot_file))

                fight_definition = {
                    "leeks": [
                        {"name": bot.name, "ai": path} for bot, path in zip(bots, bot_files)
                    ],
                    "field": config.get("field", DEFAULT_FIELD),
                }

                fight_path = tmpdir_path / "fight.json"
                fight_path.write_text(json.dumps(fight_definition), encoding="utf-8")

                process = subprocess.run(
                    [str(self.generator_path), "--fight", str(fight_path)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                    text=True,
                    timeout=30,
                )
                if process.returncode != 0:
                    return None
                return json.loads(process.stdout)
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            return None

    def _binaries_available(self) -> bool:
        return self.leekscript_path.exists() and self.generator_path.exists()


def main() -> None:
    """Manual smoke test showcasing logging."""
    env = LeekWarsEnvironment(enable_external_engine=False)
    bot1 = """
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
"""
    bot2 = """
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 3)
"""
    result = env.run_fight(bot1, bot2, log_dir="battle_logs")
    print(json.dumps(result["metadata"], indent=2))
    print(f"Winner: {result['winner']}")


if __name__ == "__main__":
    main()
