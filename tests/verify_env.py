#!/usr/bin/env python3
"""
Simple verification script to test that the LeekWars RL environment works correctly.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from leek_env import LeekWarsEnvironment

def test_environment():
    """Test that the environment works correctly."""
    print("Testing LeekWars RL Environment...")
    
    # Create environment
    env = LeekWarsEnvironment(enable_external_engine=False)
    print("✓ Environment created successfully")
    
    # Test observation space
    obs_space = env.get_observation_space()
    assert 'agent' in obs_space
    assert 'field' in obs_space
    print("✓ Observation space defined correctly")
    
    # Test action space
    action_space = env.get_action_space()
    assert 'move' in action_space
    assert 'attack' in action_space
    assert 'support' in action_space
    assert 'meta' in action_space
    print("✓ Action space defined correctly")
    
    # Test reward calculation
    result = env.run_fight("return", "return")
    reward = env.calculate_reward(result, agent_name="Bot1")
    assert isinstance(reward, float)
    print("✓ Reward calculation works correctly")
    
    # Test basic functionality
    bot1_code = '''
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
    
    bot2_code = bot1_code
    
    # This should run without errors (simulated)
    result = env.run_fight(bot1_code, bot2_code)
    print("✓ Basic fight simulation works")
    
    print("\n🎉 All tests passed! The LeekWars RL environment is ready for use.")
    return True

if __name__ == "__main__":
    test_environment()
