#!/usr/bin/env python3
"""
Enhanced LeekWars Environment with Detailed Logging
This demonstrates what the detailed logging would look like
"""

import json
import time
from typing import Dict, List, Any, Optional
import numpy as np

class EnhancedLeekWarsEnvironment:
    """Enhanced environment with detailed battle logging capability."""
    
    def __init__(self):
        self.battle_log = None
        
    def run_detailed_fight(self, bot1_code: str, bot2_code: str, 
                          detailed_logging: bool = True) -> Dict[str, Any]:
        """
        Run a fight with detailed logging.
        
        Args:
            bot1_code: LeekScript code for first bot
            bot2_code: LeekScript code for second bot
            detailed_logging: Whether to collect detailed logs
            
        Returns:
            Battle result with detailed metadata
        """
        if not detailed_logging:
            # Fallback to basic simulation
            return self._basic_simulation(bot1_code, bot2_code)
            
        # Enhanced detailed simulation
        return self._detailed_simulation(bot1_code, bot2_code)
    
    def _basic_simulation(self, bot1_code: str, bot2_code: str) -> Dict[str, Any]:
        """Basic simulation (current behavior)."""
        # Simulate fight outcome
        winner = np.random.choice(["Bot1", "Bot2", "Draw"])
        
        # Generate basic metadata
        metadata = {
            "rounds": np.random.randint(10, 50),
            "damage_dealt": np.random.randint(100, 1000),
            "actions_taken": np.random.randint(50, 200),
            "winning_strategy": np.random.choice(["aggressive", "defensive", "balanced"]),
            "timestamp": str(np.datetime64('now'))
        }
        
        return {
            "winner": winner,
            "metadata": metadata
        }
    
    def _detailed_simulation(self, bot1_code: str, bot2_code: str) -> Dict[str, Any]:
        """Enhanced simulation with detailed logging."""
        # This would be replaced with actual battle execution in a real implementation
        print("Running detailed battle simulation...")
        
        # Simulate battle with detailed tracking
        battle_info = {
            "winner": np.random.choice(["Bot1", "Bot2", "Draw"]),
            "duration": 35,
            "field_size": [20, 20],
            "timestamp": str(np.datetime64('now')),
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
        }
        
        # Simulate rounds with detailed logging
        rounds = []
        for round_num in range(1, 36):  # 35 rounds
            # Simulate entity states
            entities = [
                {
                    "id": 1,
                    "health": 100 - (round_num * 2),
                    "mana": 50 - (round_num * 0.5),
                    "position": [5 + round_num % 3, 5 + round_num % 2],
                    "weapons": ["laser", "plasma"] if round_num < 20 else ["plasma"],
                    "chips": ["shield"] if round_num > 10 else [],
                    "effects": ["shield"] if round_num > 10 else []
                },
                {
                    "id": 2,
                    "health": 100 - (round_num * 1.5),
                    "mana": 50 - (round_num * 0.3),
                    "position": [10 - round_num % 2, 10 - round_num % 3],
                    "weapons": ["plasma", "laser"] if round_num < 15 else ["laser"],
                    "chips": ["heal"] if round_num > 20 else [],
                    "effects": ["poison"] if round_num > 25 else []
                }
            ]
            
            # Simulate actions
            actions = []
            if round_num % 2 == 0:  # Even rounds - Bot1 acts
                actions.append({
                    "entity_id": 1,
                    "action_type": "move",
                    "target": [6 + round_num % 2, 5 + round_num % 3],
                    "success": True,
                    "operations_used": 15 + (round_num % 5),
                    "timestamp": f"{round_num * 0.01:.3f}"
                })
                
            if round_num % 3 == 0:  # Every 3rd round - Bot2 acts
                actions.append({
                    "entity_id": 2,
                    "action_type": "attack",
                    "target_id": 1,
                    "weapon_used": "plasma" if round_num < 20 else "laser",
                    "success": True,
                    "operations_used": 25 + (round_num % 8),
                    "timestamp": f"{round_num * 0.015:.3f}"
                })
            
            # Simulate combat events
            combat_events = []
            if round_num % 4 == 0 and round_num < 30:
                combat_events.append({
                    "event_type": "damage_dealt",
                    "attacker": 2,
                    "target": 1,
                    "amount": 10 + (round_num % 15),
                    "weapon_used": "plasma",
                    "timestamp": f"{round_num * 0.02:.3f}"
                })
            
            rounds.append({
                "round_number": round_num,
                "timestamp": f"{round_num * 0.01:.3f}",
                "entities": entities,
                "actions": actions,
                "combat_events": combat_events,
                "field_state": {
                    "obstacles": [{"position": [15, 15], "type": "wall"}] if round_num > 15 else [],
                    "effects": ["poison_cloud"] if round_num > 25 else []
                }
            })
        
        # Final metadata
        final_metadata = {
            "total_damage_dealt": 1200,
            "total_actions": 150,
            "total_operations": 1200,
            "strategy_metrics": {
                "aggressiveness": 0.7,
                "defensiveness": 0.3,
                "resource_efficiency": 0.85
            },
            "performance_summary": {
                "bot1_wins": 0,
                "bot2_wins": 1,
                "draws": 0,
                "average_round_duration": 0.085
            }
        }
        
        # Create complete battle log
        battle_log = {
            "battle_info": battle_info,
            "rounds": rounds,
            "final_metadata": final_metadata
        }
        
        self.battle_log = battle_log
        return {
            "winner": battle_info["winner"],
            "metadata": {
                "rounds": battle_info["duration"],
                "damage_dealt": final_metadata["total_damage_dealt"],
                "actions_taken": final_metadata["total_actions"],
                "winning_strategy": "balanced" if battle_info["winner"] == "Bot2" else "aggressive",
                "timestamp": battle_info["timestamp"]
            },
            "detailed_log": battle_log
        }

def main():
    """Demonstrate enhanced logging."""
    print("=== Enhanced LeekWars Environment Demo ===")
    
    # Create enhanced environment
    env = EnhancedLeekWarsEnvironment()
    
    # Sample bot code
    bot1 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 5)
'''
    
    bot2 = '''
let me = Fight.getEntity()
let enemy = me.getClosestEnemy()
me.moveToward(enemy, 3)
'''
    
    # Run detailed fight
    print("\n1. Running detailed battle simulation...")
    result = env.run_detailed_fight(bot1, bot2, detailed_logging=True)
    
    print(f"Battle Winner: {result['winner']}")
    print(f"Battle Metadata: {result['metadata']}")
    
    if 'detailed_log' in result:
        print("\n2. Detailed Battle Log Structure:")
        log = result['detailed_log']
        print(f"Battle Info: {list(log['battle_info'].keys())}")
        print(f"Rounds: {len(log['rounds'])} rounds")
        print(f"Final Metadata Keys: {list(log['final_metadata'].keys())}")
        
        # Show first few rounds of detailed info
        print("\n3. Sample Round Data (Round 1):")
        first_round = log['rounds'][0]
        print(f"  Round {first_round['round_number']}:")
        print(f"    Entities: {len(first_round['entities'])}")
        print(f"    Actions: {len(first_round['actions'])}")
        print(f"    Combat Events: {len(first_round['combat_events'])}")
        
        if first_round['actions']:
            print(f"    First Action: {first_round['actions'][0]}")
            
        if first_round['combat_events']:
            print(f"    First Combat Event: {first_round['combat_events'][0]}")
    
    print("\n=== Enhanced Logging Ready for RL Training ===")
    print("This structure provides:")
    print("- Per-round entity states")
    print("- Action-by-action details") 
    print("- Combat event history")
    print("- Resource usage tracking")
    print("- Strategy metrics for training")

if __name__ == "__main__":
    main()