# LeekWars RL Environment - Enhancement Plan

## Current Situation

We have a Python-based simulation framework that:
- Provides basic battle metadata (rounds, damage, actions, strategy)
- Cannot provide the detailed logging you requested (per-turn actions, consequences)
- Works as a proof-of-concept but lacks the full battle tracing

## How to Add Detailed Logging

### Option 1: Enhance Current Python Framework (Recommended)
We can enhance our Python implementation to capture more detailed information during simulation.

### Option 2: Integrate with C++ Fight Generator (Advanced)
This would require deeper integration with the C++ codebase.

## Proposed Solution: Enhanced Python Simulation

I'll create an enhanced version of our environment that provides richer logging while staying within the Python ecosystem.

### Enhanced Logging Structure

```json
{
  "battle_info": {
    "winner": "Bot2",
    "duration": 35,
    "field_size": [20, 20],
    "timestamp": "2025-12-23T21:37:07"
  },
  "rounds": [
    {
      "round_number": 1,
      "timestamp": "0.000",
      "entities": [
        {
          "id": 1,
          "health": 100,
          "mana": 50,
          "position": [5, 5],
          "weapons": ["laser"],
          "chips": [],
          "effects": []
        },
        {
          "id": 2,
          "health": 100,
          "mana": 50,
          "position": [10, 10],
          "weapons": ["plasma"],
          "chips": [],
          "effects": []
        }
      ],
      "actions": [
        {
          "entity_id": 1,
          "action_type": "move",
          "target": [6, 5],
          "success": true,
          "operations_used": 15,
          "timestamp": "0.012"
        }
      ],
      "combat_events": [
        {
          "event_type": "damage_dealt",
          "attacker": 1,
          "target": 2,
          "amount": 15,
          "weapon_used": "laser",
          "timestamp": "0.045"
        }
      ]
    }
  ],
  "final_metadata": {
    "total_damage_dealt": 1200,
    "total_actions": 150,
    "strategy_metrics": {
      "aggressiveness": 0.7,
      "defensiveness": 0.3,
      "resource_efficiency": 0.85
    }
  }
}
```

## Implementation Approach

I'll create a new enhanced version of the environment that can produce this detailed logging structure. This will:
1. Track entity states throughout the battle
2. Record actions with full details
3. Log combat events
4. Provide rich metadata for training

This approach keeps us in Python while delivering the detailed logging capability you requested.