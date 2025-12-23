# LeekWars Reinforcement Learning Environment

This repository hosts a fully scripted training arena for LeekWars style agents.
It provides a deterministic simulator, exhaustive JSON logging, a scenario
runner that scales battle execution across CPU cores, and a CLI interface for
arena operations. The environment is designed for rapid experimentation with
neural policies without depending on the official LeekWars infrastructure.

## Features

- **Deterministic simulator** with configurable seeds, field sizes, stats, and
  initiative rules.
- **High resolution telemetry**: every battle exports metadata, per-round state
  snapshots, action traces, and analysis metrics in structured JSON.
- **Scenario YAML runner** capable of launching dozens of fights in parallel,
  perfect for RL evaluation loops or regression suites.
- **Arena CLI** for quick duels, scripted tournaments, or scenario execution.
- **Sample scenario definitions** to demonstrate workflow and logging layout.

## Quick Start

```bash
git clone <repo>
cd LeekWarsRLEnv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run a duel

```bash
python src/arena.py duel \
  --bot1-file src/basic_bot.leek \
  --bot2-file src/basic_bot.leek \
  --log-dir logs/duels
```

### Execute scenarios in parallel

```bash
python src/arena.py scenario scenarios/sample_scenarios.yml \
  --log-dir logs/runs --summary logs/summary.json
```

Each battle produces a structured JSON log (see `logs/duels/battle_<id>.json`) and
the summary file aggregates metadata and win rates for downstream analysis.

## Module Overview

| Path | Description |
| --- | --- |
| `src/leek_env.py` | Core environment + simulator with logging/export helpers. |
| `src/scenario_runner.py` | YAML driven orchestrator with parallel execution and summaries. |
| `src/arena.py` | Command line interface for duels and scenarios. |
| `scenarios/sample_scenarios.yml` | Example scenario configuration. |

## Testing

```bash
pytest -q
```

The suite exercises environment initialization, metadata emission, and logging.
For ad-hoc validation run `python tests/verify_env.py`.

## Native Toolchain (optional)

To build the upstream LeekWars binaries locally, install LLVM 18+ alongside the
standard build toolchain:

```bash
sudo apt install build-essential clang llvm-18 llvm-18-dev llvm-18-tools libgmp-dev libomp-dev
```

The bundled Makefiles automatically detect `llvm-config-19`, `llvm-config-18`, or
`llvm-config` (in that order). If you use a different LLVM version, ensure the
matching `llvm-config-<version>` is on `PATH` or set `LLVM_CONFIG=/path/to/llvm-config`
when invoking `make`.

## Logs and Metadata

Each battle JSON contains:

- `metadata`: rounds, duration, total damage, RNG seed, and log path.
- `analysis`: per-bot metrics (damage, mana, efficiency), global statistics, and
  timeline summarizing events.
- `detailed_log`: per-round entity states, action traces, and final state.

These structures are optimized for downstream analytics pipelines and can be
consumed by the provided scenario runner or external RL tooling.
