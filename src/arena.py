#!/usr/bin/env python3
"""
Command line arena utilities for the LeekWars RL environment.

Usage examples:

    # Run a basic duel with inline code
    python src/arena.py duel --bot1-file src/basic_bot.leek --bot2-file src/basic_bot.leek

    # Execute a full scenario definition
    python src/arena.py scenario scenarios/sample_scenarios.yml --summary logs/summary.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Optional

from leek_env import LeekWarsEnvironment
from scenario_runner import ScenarioRunner


def _read_source(reference: str) -> str:
    path = Path(reference)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return reference


def _load_config(path: Optional[str]) -> Dict[str, Any]:
    if not path:
        return {}
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file {path} does not exist.")
    text = config_path.read_text(encoding="utf-8")
    if path.endswith(".json"):
        return json.loads(text)
    try:
        import yaml  # Lazy import to avoid dependency when unused
    except ImportError as exc:
        raise RuntimeError("pyyaml is required for YAML config support.") from exc
    return yaml.safe_load(text) or {}


def run_duel(args: argparse.Namespace) -> None:
    env = LeekWarsEnvironment(enable_external_engine=args.use_external)
    bot1 = {
        "name": args.bot1_name,
        "code": _read_source(args.bot1_file),
        "team": 0,
        "metadata": {"role": "agent"},
    }
    bot2 = {
        "name": args.bot2_name,
        "code": _read_source(args.bot2_file),
        "team": 1,
        "metadata": {"role": "opponent"},
    }
    config = _load_config(args.config)
    if args.seed is not None:
        config["seed"] = args.seed
    result = env.run_battle([bot1, bot2], fight_config=config, log_dir=args.log_dir)
    print(json.dumps(result["metadata"], indent=2))
    print(f"\nWinner: {result['winner']}")
    print(f"Reward (agent): {env.calculate_reward(result, agent_name=args.bot1_name)}")


def run_scenario(args: argparse.Namespace) -> None:
    runner = ScenarioRunner(max_workers=args.workers)
    summary = runner.run_file(args.scenario, log_root=args.log_dir)
    if args.summary:
        runner.save_summary(summary, args.summary)
    print(json.dumps(summary, indent=2))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LeekWars Arena CLI")
    subparsers = parser.add_subparsers(dest="command")

    duel_parser = subparsers.add_parser("duel", help="Run a single duel between bots.")
    duel_parser.add_argument("--bot1-file", required=True, help="Path or inline code.")
    duel_parser.add_argument("--bot2-file", required=True, help="Path or inline code.")
    duel_parser.add_argument("--bot1-name", default="Bot1", help="Display name.")
    duel_parser.add_argument("--bot2-name", default="Bot2", help="Display name.")
    duel_parser.add_argument("--log-dir", default=None, help="Directory for JSON logs.")
    duel_parser.add_argument("--config", help="Optional JSON/YAML config.", default=None)
    duel_parser.add_argument("--seed", type=int, default=None, help="Force RNG seed.")
    duel_parser.add_argument(
        "--use-external",
        action="store_true",
        help="Attempt to run fights via the native generator.",
    )
    duel_parser.set_defaults(func=run_duel)

    scenario_parser = subparsers.add_parser(
        "scenario", help="Run a set of battles defined by a YAML scenario file."
    )
    scenario_parser.add_argument("scenario", help="Scenario YAML definition.")
    scenario_parser.add_argument("--log-dir", default=None, help="Base log directory.")
    scenario_parser.add_argument(
        "--summary", default=None, help="Optional path to summary JSON."
    )
    scenario_parser.add_argument(
        "--workers", type=int, default=None, help="Maximum parallel workers."
    )
    scenario_parser.set_defaults(func=run_scenario)
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
