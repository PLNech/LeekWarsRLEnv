# LeekWars RL Environment - Enhanced Logging

## Current Limitations

The current environment provides only basic metadata. To achieve the detailed logging you requested, we need to enhance the battle execution to capture:

1. **Round-by-round state information**
2. **Individual actions taken by each bot**
3. **Combat events and consequences**
4. **Resource consumption per round**

## Enhanced Implementation Plan

I'll modify the environment to provide comprehensive battle logging with:
- Per-round state snapshots
- Action-by-action recording
- Combat event tracking
- Resource usage metrics

However, since we're working with the simulated environment and not the actual fight generator, I'll provide a framework for how this enhanced logging would work in a real implementation.

## Enhanced Logging Structure

The enhanced logging would capture:

```json
{
  "battle_info": {
    "winner": "Bot1",
    "duration": 35,
    "field_size": [20, 20],
    "timestamp": "2025-12-23T21:37:07"
  },
  "rounds": [
    {
      "round_number": 1,
      "leek_states": [
        {
          "id": 1,
          "health": 100,
          "mana": 50,
          "position": [5, 5],
          "weapons": ["laser", "plasma"],
          "effects": ["shield"]
        }
      ],
      "actions": [
        {
          "leek_id": 1,
          "action_type": "move",
          "target_position": [6, 5],
          "success": true,
          "operations_used": 15,
          "timestamp": "0.123"
        }
      ],
      "combat_events": [
        {
          "event_type": "damage_dealt",
          "attacker": 1,
          "target": 2,
          "amount": 25,
          "weapon_used": "laser"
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

## Implementation Notes

For a production implementation with actual fight generator integration, we would:

1. **Modify the run_fight method** to collect detailed round-by-round data
2. **Add state tracking hooks** in the game engine
3. **Implement action recording** at the game engine level
4. **Add combat event logging** for all interactions
5. **Provide configurable logging levels** (basic, detailed, full trace)

This enhanced logging would provide the rich metadata needed for sophisticated gradient descent and backpropagation training as requested.