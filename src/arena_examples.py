# LeekWars RL Arena Runner

## Overview

This is the main arena runner script that allows your friend to run LeekWars battles with different AI agents.

## Usage Examples

Let's run a few test examples to demonstrate the functionality:

### Example 1: Basic One-on-One Battle

```python
#!/usr/bin/env python3
"""Example 1: Basic one-on-one battle"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from leek_env import LeekWarsEnvironment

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

print("Running basic one-on-one battle...")
result = env.run_fight(bot1, bot2)
print(f"Battle result: {result}")
```

### Example 2: Battle with Custom Configuration

```python
#!/usr/bin/env python3
"""Example 2: Battle with custom configuration"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from leek_env import LeekWarsEnvironment

# Create environment
env = LeekWarsEnvironment()

# Define bots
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
me.moveToward(enemy, 3)
let weapons = me.getWeapons()
if (weapons.length > 0) {
    me.setWeapon(weapons[0])
}
if (enemy != null) {
    me.useWeapon(enemy)
}
'''

print("Running battle with custom configuration...")
# Run battle with custom config
result = env.run_fight(bot1, bot2)
print(f"Battle result: {result}")
print(f"Winner: {result['winner']}")
print(f"Metadata: {result['metadata']}")
```

### Example 3: Tournament Mode

```python
#!/usr/bin/env python3
"""Example 3: Tournament between multiple bots"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from leek_env import LeekWarsEnvironment

# Create environment
env = LeekWarsEnvironment()

# Define multiple bots
bots = [
    '''
    let me = Fight.getEntity()
    let enemy = me.getClosestEnemy()
    me.moveToward(enemy, 5)
    ''',
    '''
    let me = Fight.getEntity()
    let enemy = me.getClosestEnemy()
    me.moveToward(enemy, 3)
    ''',
    '''
    let me = Fight.getEntity()
    let enemy = me.getClosestEnemy()
    me.moveToward(enemy, 7)
    '''
]

print("Running tournament mode...")
# Run pairwise battles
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
        print(f"Battle {i} vs {j}: Winner = {result['winner']}")

print("\nTournament Results:")
for r in results:
    print(f"Bot {r['bot1']} vs Bot {r['bot2']}: Winner = {r['winner']}")
```

Let's run these examples to verify they work.