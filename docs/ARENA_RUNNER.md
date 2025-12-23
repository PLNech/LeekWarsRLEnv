# LeekWars RL Environment - Arena Runner

## Overview

This document describes the arena runner system that allows your friend to run LeekWars battles with different AI agents.

## Core Components

### 1. Arena Runner Script

The main arena runner is `arena.py` which provides multiple ways to run battles.

### 2. API for Input Workers

The system accepts worker configurations through:
- Direct LeekScript code strings
- File paths to LeekScript files
- Predefined bot templates
- Custom configuration objects

## Usage Examples

### Basic One-on-One Battle

```python
# arena.py - Basic battle between two bots
from src.leek_env import LeekWarsEnvironment

# Create environment
env = LeekWarsEnvironment()

# Define two simple bots
bot1 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

bot2 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

# Run battle
result = env.run_fight(bot1, bot2)
print(f"Winner: {result['winner']}")
print(f"Metadata: {result['metadata']}")
```

### Battle with File-based Bots

```python
# arena.py - Battle using bot files
import os
from src.leek_env import LeekWarsEnvironment

env = LeekWarsEnvironment()

# Load bots from files
bot1_file = "bots/basic_bot.leek"
bot2_file = "bots/advanced_bot.leek"

with open(bot1_file, 'r') as f:
    bot1_code = f.read()

with open(bot2_file, 'r') as f:
    bot2_code = f.read()

result = env.run_fight(bot1_code, bot2_code)
print(f"Battle result: {result}")
```

### Tournament Mode

```python
# arena.py - Tournament between multiple bots
from src.leek_env import LeekWarsEnvironment
import random

env = LeekWarsEnvironment()

# List of bot codes
bots = [
    "let me = Fight.getEntity(); let enemy = me.getClosestEnemy(); me.moveToward(enemy, 5);",
    "let me = Fight.getEntity(); let enemy = me.getClosestEnemy(); me.moveToward(enemy, 3);",
    # ... more bots
]

# Run tournament
results = []
for i in range(len(bots)):
    for j in range(i+1, len(bots)):
        bot1 = bots[i]
        bot2 = bots[j]
        result = env.run_fight(bot1, bot2)
        results.append({
            'bot1': i,
            'bot2': j,
            'winner': result['winner'],
            'metadata': result['metadata']
        })

# Analyze results
print("Tournament Results:")
for r in results:
    print(f"Bot {r['bot1']} vs Bot {r['bot2']}: Winner = {r['winner']}")
```

### Parallel Battle Runner

```python
# arena.py - Run multiple battles in parallel
from concurrent.futures import ThreadPoolExecutor
from src.leek_env import LeekWarsEnvironment
import threading

def run_single_battle(env, bot1, bot2, battle_id):
    """Run a single battle"""
    result = env.run_fight(bot1, bot2)
    return {
        'battle_id': battle_id,
        'result': result
    }

# Create environment
env = LeekWarsEnvironment()

# Define bots
bots = [
    "let me = Fight.getEntity(); let enemy = me.getClosestEnemy(); me.moveToward(enemy, 5);",
    "let me = Fight.getEntity(); let enemy = me.getClosestEnemy(); me.moveToward(enemy, 3);",
    # ... more bots
]

# Run battles in parallel
with ThreadPoolExecutor(max_workers=4) as executor:
    futures = []
    battle_id = 0
    
    for i in range(len(bots)):
        for j in range(i+1, len(bots)):
            bot1 = bots[i]
            bot2 = bots[j]
            future = executor.submit(run_single_battle, env, bot1, bot2, battle_id)
            futures.append(future)
            battle_id += 1
    
    # Collect results
    results = [future.result() for future in futures]

print(f"Completed {len(results)} parallel battles")
```

### Battle with Custom Configuration

```python
# arena.py - Battle with custom settings
from src.leek_env import LeekWarsEnvironment

env = LeekWarsEnvironment()

# Custom fight configuration
fight_config = {
    'field_size': (20, 20),
    'starting_health': 100,
    'max_rounds': 100,
    'difficulty': 'medium'
}

bot1 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

bot2 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

# Run battle with configuration
result = env.run_fight(bot1, bot2, fight_config)
print(f"Battle with config: {result}")
```

### Battle Analysis and Logging

```python
# arena.py - Battle with detailed analysis
from src.leek_env import LeekWarsEnvironment
import json

env = LeekWarsEnvironment()

bot1 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

bot2 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

# Run battle
result = env.run_fight(bot1, bot2)

# Analyze and log
print("Battle Analysis:")
print(f"Winner: {result['winner']}")
print(f"Rounds played: {result['metadata'].get('rounds', 0)}")
print(f"Damage dealt: {result['metadata'].get('damage_dealt', 0)}")
print(f"Actions taken: {result['metadata'].get('actions_taken', 0)}")

# Save detailed metadata
with open('battle_log.json', 'w') as f:
    json.dump(result, f, indent=2)

print("Detailed battle log saved to battle_log.json")
```

## API Reference

### `LeekWarsEnvironment.run_fight(bot1_code, bot2_code, fight_config=None)`

**Parameters:**
- `bot1_code`: LeekScript code for first bot (string)
- `bot2_code`: LeekScript code for second bot (string)  
- `fight_config`: Optional configuration dictionary

**Returns:**
- Dictionary with battle result and metadata

### `LeekWarsEnvironment.get_observation_space()`

**Returns:**
- Dictionary defining the observation space for RL agents

### `LeekWarsEnvironment.get_action_space()`

**Returns:**
- Dictionary defining available actions for agents

### `LeekWarsEnvironment.calculate_reward(fight_result)`

**Parameters:**
- `fight_result`: Dictionary from `run_fight`

**Returns:**
- Float reward value for the agent

## Installation and Setup

1. Clone the repository:
```bash
git clone [repository-url]
cd leekwars-rl-env
```

2. Initialize submodules:
```bash
git submodule update --init --recursive
```

3. Build components (if needed):
```bash
cd libs/leekscript-next && make
cd libs/leek-wars-generator-next && make
```

4. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

Run a basic battle:
```bash
cd /path/to/leekwars-rl-env
PYTHONPATH=./src python -c "
from src.leek_env import LeekWarsEnvironment
env = LeekWarsEnvironment()
result = env.run_fight('let me = Fight.getEntity(); me.moveToward(Fight.getEntity().getClosestEnemy(), 5);', 'let me = Fight.getEntity(); me.moveToward(Fight.getEntity().getClosestEnemy(), 5);')
print('Battle result:', result)
"
```

## File Structure

```
leekwars-rl-env/
├── src/
│   ├── leek_env.py          # Core environment
│   └── arena.py             # Arena runner
├── bots/
│   ├── basic_bot.leek         # Sample bot 1
│   └── advanced_bot.leek      # Sample bot 2
├── tests/
│   └── test_arena.py          # Test suite
└── README.md                # This file
```