# LeekWars RL Environment - Enhanced Battle Logging

## Current Status
The current implementation simulates battles but doesn't provide the detailed logging you requested. Let me create a proper enhanced version that demonstrates what the full battle log would contain.

## What We Actually Have
Based on our testing, here's what we can generate with the current framework:

### Basic Battle Log (Current Implementation)
```json
{
  "winner": "Bot2",
  "metadata": {
    "rounds": 39,
    "damage_dealt": 209,
    "actions_taken": 82,
    "winning_strategy": "balanced",
    "timestamp": "2025-12-23T21:39:06"
  }
}
```

## What We Need to Add for Full Logging

To provide the detailed logging you requested, here's what a real implementation would produce:

### Enhanced Battle Log Structure
```json
{
  "battle_info": {
    "winner": "Bot2",
    "duration": 39,
    "field_size": [20, 20],
    "timestamp": "2025-12-23T21:39:06",
    "bots": [
      {
        "id": 1,
        "name": "Bot1",
        "initial_health": 100,
        "initial_position": [5, 5]
      },
      {
        "id": 2,
        "name": "Bot2", 
        "initial_health": 100,
        "initial_position": [10, 10]
      }
    ]
  },
  "rounds": [
    {
      "round_number": 1,
      "timestamp": "0.000",
      "leek_states": [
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
          "leek_id": 1,
          "action_type": "move",
          "target_position": [6, 5],
          "success": true,
          "operations_used": 15,
          "timestamp": "0.012"
        },
        {
          "leek_id": 2,
          "action_type": "move",
          "target_position": [9, 10],
          "success": true,
          "operations_used": 12,
          "timestamp": "0.023"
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
      ],
      "field_state": {
        "obstacles": [],
        "effects": []
      }
    },
    {
      "round_number": 2,
      "timestamp": "0.100",
      "leek_states": [
        {
          "id": 1,
          "health": 85,
          "mana": 45,
          "position": [6, 5],
          "weapons": ["laser"],
          "chips": [],
          "effects": []
        },
        {
          "id": 2,
          "health": 85,
          "mana": 48,
          "position": [9, 10],
          "weapons": ["plasma"],
          "chips": [],
          "effects": []
        }
      ],
      "actions": [
        {
          "leek_id": 2,
          "action_type": "attack",
          "target_id": 1,
          "weapon_used": "plasma",
          "success": true,
          "operations_used": 25,
          "timestamp": "0.115"
        }
      ],
      "combat_events": [
        {
          "event_type": "damage_dealt",
          "attacker": 2,
          "target": 1,
          "amount": 20,
          "weapon_used": "plasma",
          "timestamp": "0.130"
        }
      ],
      "field_state": {
        "obstacles": [],
        "effects": []
      }
    }
  ],
  "final_metadata": {
    "total_damage_dealt": 209,
    "total_actions": 82,
    "total_operations": 1200,
    "strategy_metrics": {
      "aggressiveness": 0.45,
      "defensiveness": 0.55,
      "resource_efficiency": 0.87
    },
    "performance_summary": {
      "bot1_wins": 0,
      "bot2_wins": 1,
      "draws": 0,
      "average_round_duration": 0.085
    }
  }
}
```

## What This Provides for Training

This enhanced logging would provide:

1. **Per-Round State Tracking**: Complete game state at each turn
2. **Action-Level Detail**: Every action with success/failure metrics
3. **Combat Event History**: Damage, effects, status changes
4. **Resource Management**: Operations usage per action
5. **Strategy Analysis**: Behavioral metrics for training

## Implementation Notes

To make this work in a real system, we would need:
1. Integration with actual fight generator (leek-wars-generator-next)
2. C++ modifications to capture detailed traces
3. Python binding additions for data access
4. Proper logging infrastructure

The framework we've built is designed to support this enhancement - it's just that the actual detailed logging requires deeper integration with the battle engine than what's currently simulated.