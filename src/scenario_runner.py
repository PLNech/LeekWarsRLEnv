#!/usr/bin/env python3
"""
Scenario runner for the LeekWars RL environment.

It loads YAML definitions describing multiple battle scenarios and executes
them in parallel, exporting per-run logs as well as consolidated statistics.
"""

from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import yaml

from leek_env import LeekWarsEnvironment


class ScenarioRunner:
    """Execute battle scenarios declared via YAML definitions."""

    def __init__(
        self,
        env_factory: Optional[Any] = None,
        max_workers: Optional[int] = None,
    ) -> None:
        self.env_factory = env_factory or (lambda: LeekWarsEnvironment())
        self.max_workers = max_workers or max(1, os.cpu_count() or 1)

    def run_file(
        self, scenario_path: str, log_root: Optional[str] = None
    ) -> Dict[str, Any]:
        config = self._load_config(scenario_path)
        scenarios = config.get("scenarios", [])
        if not scenarios:
            raise ValueError("Scenario file does not define any scenarios.")

        base_log_dir = Path(
            log_root or config.get("log_dir") or Path("battle_logs")
        ).resolve()
        base_log_dir.mkdir(parents=True, exist_ok=True)

        scenario_runs: Dict[str, List[Dict[str, Any]]] = {
            scenario["name"]: [] for scenario in scenarios
        }
        scenario_meta = {scenario["name"]: scenario for scenario in scenarios}

        tasks: List[Tuple[str, Any]] = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            for scenario in scenarios:
                scenario_log_dir = base_log_dir / scenario["name"]
                scenario_log_dir.mkdir(parents=True, exist_ok=True)
                repetitions = scenario.get("repetitions", 1)
                for run_idx in range(repetitions):
                    future = executor.submit(
                        self._execute_single_run,
                        scenario,
                        run_idx,
                        scenario_log_dir,
                    )
                    tasks.append((scenario["name"], future))

            for scenario_name, future in tasks:
                scenario_runs[scenario_name].append(future.result())

        summaries = []
        for name, runs in scenario_runs.items():
            summary = self._summarize_runs(name, runs, base_log_dir)
            summary["definition"] = {
                k: v
                for k, v in scenario_meta[name].items()
                if k not in {"bots", "repetitions"}
            }
            summaries.append(summary)

        return {"log_dir": str(base_log_dir), "scenarios": summaries}

    def save_summary(self, summary: Dict[str, Any], path: str) -> Path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return destination

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _execute_single_run(
        self,
        scenario: Dict[str, Any],
        run_idx: int,
        log_dir: Path,
    ) -> Dict[str, Any]:
        env: LeekWarsEnvironment = self.env_factory()
        bots = self._load_bots(scenario["bots"])
        fight_config = scenario.get("config", {}).copy()
        base_seed = scenario.get("seed")
        if base_seed is not None:
            fight_config["seed"] = int(base_seed) + run_idx
        fight_config.setdefault("name", scenario["name"])
        result = env.run_battle(bots, fight_config=fight_config, log_dir=str(log_dir))
        return {
            "run_id": run_idx,
            "winner": result["winner"],
            "battle_id": result["battle_id"],
            "rounds": result["metadata"]["rounds"],
            "analysis": result["analysis"],
            "metadata": result["metadata"],
        }

    def _load_bots(self, bots: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if len(bots) < 2:
            raise ValueError("Each scenario must define at least two bots.")
        resolved: List[Dict[str, Any]] = []
        for idx, bot in enumerate(bots):
            source = bot.get("code")
            if source is None:
                path = bot.get("path")
                if not path:
                    raise ValueError("Bot requires either 'code' or 'path'.")
                source = Path(path).read_text(encoding="utf-8")
            resolved.append(
                {
                    "name": bot.get("name", f"Bot{idx+1}"),
                    "code": source,
                    "team": bot.get("team", idx),
                    "metadata": bot.get("metadata", {}),
                }
            )
        return resolved

    def _summarize_runs(
        self, name: str, runs: Sequence[Dict[str, Any]], base_log_dir: Path
    ) -> Dict[str, Any]:
        win_counts: Dict[str, int] = {}
        for run in runs:
            winner = run["winner"] or "draw"
            win_counts[winner] = win_counts.get(winner, 0) + 1
        return {
            "name": name,
            "runs": runs,
            "wins": win_counts,
            "log_directory": str(base_log_dir / name),
        }

    def _load_config(self, scenario_path: str) -> Dict[str, Any]:
        payload = Path(scenario_path).read_text(encoding="utf-8")
        data = yaml.safe_load(payload)
        if not isinstance(data, dict):
            raise ValueError("Scenario file must define a mapping.")
        return data


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run LeekWars battle scenarios.")
    parser.add_argument("scenario", help="Path to scenario YAML file.")
    parser.add_argument(
        "--log-dir", help="Optional directory to emit logs into.", default=None
    )
    parser.add_argument(
        "--summary",
        help="Optional path to write aggregated summary JSON.",
        default=None,
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        help="Maximum number of parallel workers.",
    )
    return parser


def main() -> None:
    parser = _build_arg_parser()
    args = parser.parse_args()
    runner = ScenarioRunner(max_workers=args.workers)
    summary = runner.run_file(args.scenario, log_root=args.log_dir)
    if args.summary:
        runner.save_summary(summary, args.summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
