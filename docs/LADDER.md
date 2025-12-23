# Ladder Climb Toolkit

Agents targeting the top LeekWars ladder need a feedback loop that translates
battle telemetry into actionable strategy insights. This document outlines how
to use the environment’s logs to support that climb.

## Post-Fight Reports

1. After each duel, load the exported JSON log:
   - `metadata`: rounds, total damage, seed, execution duration.
   - `analysis.per_bot`: damage dealt/taken, mana spent, survival rounds, action
     breakdown, shield usage.
   - `analysis.timeline`: per-round events (damage spikes, chip activations).
2. Render dashboards/plots (e.g., Jupyter or Grafana) to visualize:
   - Health over time
   - Damage heatmaps
   - Action distribution pie charts

## Trend Tracking

1. Aggregate summaries from scenario runs to compute:
   - Win rates per opponent archetype
   - Efficiency metrics (damage per action, resource usage)
   - Average rounds to victory/defeat
2. Use Elo-like systems or Bayesian ratings to estimate ladder readiness before
   deploying updates.

## Failure Analysis

1. Identify root causes via metadata:
   - Sudden health drops ⇒ burst chip issues
   - Low damage despite many actions ⇒ poor targeting scripts
   - High mana spend + low effectiveness ⇒ adjust chip usage
2. Tag logs with manual annotations (e.g., `"cause": "caught out of position"`)
   to build a searchable database of mistakes.

## Deployment Checklist

- Validate new NN/AI via targeted scenarios (turtle, rush, mirror matches).
- Compare against previous best via `scenario_runner` regression suites.
- Export a clean LeekScript version of the NN-controlled policy for submission.
- Store metadata + commit hashes so you can roll back if ladder performance
  dips.

By feeding detailed logs and aggregated analytics to players and trainers, this
environment becomes a strategic coach, highlighting concrete steps needed to
reach (and maintain) top ladder positions.
