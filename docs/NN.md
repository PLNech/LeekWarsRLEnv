# Neural Network Integration Guide

This document explains how to connect a policy network to the LeekWars RL
environment for training and evaluation.

## Observation Encoding

1. **Call** `env.get_observation_space()` to inspect the schema.
2. **Map** each field to tensors:
   - `agent` → continuous vector `[health, mana, initiative, pos_x, pos_y, effects...]`
   - `enemies` → fixed-size array (pad missing) storing per-enemy stats
   - `field.team_summary` → global features
3. **Combine** via concatenation or multi-head encoders (MLP for globals, CNN for
   spatial grids if you expand the field representation).

## Action Decoding

1. `env.get_action_space()` describes discrete heads:
   - `move`, `attack`, `support`, `meta`
2. For each head, emit logits/probabilities. The environment expects high-level
   directives, so map NN outputs to LeekScript macros (e.g., `move="toward_enemy"`
   translates to a script snippet that moves toward the closest enemy).
3. Keep deterministic seeds per rollout so you can reproduce a trajectory when
   debugging policy outputs.

## Training Loop Pattern

```
env = LeekWarsEnvironment(...)
policy = YourModel(...)
replay = []
for iteration in range(N):
    battles = scenario_runner(...)  # parallel rollouts
    for fight in battles:
        reward = env.calculate_reward(fight, agent_name="Bot1")
        observation = extract_observation(fight["analysis"])
        replay.append((observation, reward, fight))
    policy.update(replay_batch)
```

## Reward Shaping & Metadata

- Use `fight["analysis"]["per_bot"][bot_name]` to derive additional signals:
  damage dealt, survival rounds, mana efficiency, etc.
- Append custom metrics to the JSON logs (e.g., predicted win probability) so
  the learner can audit itself after training runs.

## Exporting Policies

- After each training session, export the NN weights and optionally translate
  the current strategy into a canonical LeekScript bot for ladder deployment.
- Version the exports alongside scenario definitions to trace regressions.

This guide focuses on the integration workflow; adapt the neural architecture
to your preferred RL algorithm (A3C, PPO, evolutionary strategies, etc.).
