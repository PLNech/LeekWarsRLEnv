# LeekWars Fight Generator Analysis

## What We Have

### 1. Fight Generator Architecture
The fight generator is a C++ system with these key components:
- **Fight.cpp**: Main fight execution loop
- **Simulator.cpp**: Core game simulation logic
- **Action classes**: Each action type (Move, Attack, UseChip, etc.)
- **Action.hpp**: Enum of all action types
- **Report.cpp**: Generates battle reports

### 2. Current Implementation Reality

Our current Python environment is a **simulation layer** that:
- Uses `run_fight()` to simulate battles
- Returns basic metadata (rounds, damage, actions, strategy)
- Doesn't actually execute the C++ fight generator

### 3. How to Add Detailed Logging

To get detailed logging like you want, we have two approaches:

## Approach 1: Extend Python Interface to Call C++ with Logging

We can modify the fight generator to:
1. Add logging hooks in C++ code
2. Export detailed battle traces via JSON or similar format
3. Access this from Python

## Approach 2: Python-Based Detailed Simulation

Create a detailed Python simulation that mimics the fight generator behavior with full logging.

## What the Fight Generator Actually Does

Looking at Fight.cpp, the core battle loop:
1. Initialize entities and teams
2. Execute turns in order (ActionEntityTurn)
3. Each entity executes AI code
4. Actions are recorded in `actions` collection
5. Battle ends when conditions met
6. Report is generated

## Action Types Available

From Action.hpp, we have these action types:
- START_FIGHT, USE_WEAPON, USE_CHIP, SET_WEAPON, END_FIGHT
- PLAYER_DEAD, NEW_TURN, ENTITY_TURN, END_TURN
- MOVE_TO, KILL, HEAL, VITALITY, RESURRECT
- LOST_TP, LOST_LIFE, LOST_MP, etc.
- SAY, LAMA, SHOW_CELL
- EFFECT_ADD, EFFECT_REMOVE, etc.

## What Detailed Logging Would Include

If we could enhance the C++ generator to provide detailed logging, it would include:
1. **Per-turn state snapshots** of all entities
2. **Every action executed** with timing and success
3. **Combat events** (damage, healing, effects)
4. **Resource usage** per action (operations)
5. **Full battle timeline** with timestamps

## How to Implement This

### Step 1: Modify Fight.cpp to Add Logging
In the fight loop, we'd add logging calls:
```cpp
// In Fight.cpp around line 65-70
try {
    if (entity->ai) {
        entity->ai->execute(vm, vm_v1);
        // Add logging here after each AI execution
        logAction(entity, "AI_EXECUTION", vm.operations);
    }
} catch (...) {
    // Log exceptions
}
```

### Step 2: Add Logging Infrastructure
Create a logging system that:
- Records entity states before/after actions
- Tracks resource consumption
- Captures all combat events
- Exports to JSON format for Python consumption

### Step 3: Expose Through Python
Add Python bindings to access the detailed logs.

## What's Possible Without Deep C++ Changes

We can enhance our current Python simulation to:
1. Track more detailed state during simulation
2. Record more granular action information
3. Provide better metadata structure

But to get true battle-by-battle detailed logging like you requested, we'd need to:
1. Either integrate with the actual C++ fight generator
2. Or build a detailed Python simulation that mimics the full behavior

The challenge is that the actual fight generator is written in C++ and would require:
- C++ compilation skills
- Deep understanding of the internal APIs
- Integration with Python through bindings