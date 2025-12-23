# LeekWars RL Environment - Project Documentation

## Project Overview
This project aims to build a Reinforcement Learning environment for LeekWars, a turn-based programming game where players write AI code to control virtual leeks in combat.

## LeekScript Language Details

### Language Characteristics
- Imperative, functional, object-oriented, and loosely typed language
- Inspired by JavaScript, PHP, and Java
- Dynamically typed with a compiled just-in-time approach
- Designed to be simple for beginners but with rich functionality
- Includes a large standard library of functions and data structures (lists, maps, sets, etc.)

### Purpose
- Created specifically for Leek Wars to program artificial intelligence for leeks
- Used on the server to generate fights between leeks
- Executed in the game environment to control leek behavior

### Key Features
- Over 300 standard functions organized in one comprehensive page
- 10-chapter tutorial designed for beginners
- Comprehensive cheat sheet for advanced players
- Designed to be easy to learn for beginners while providing rich functionality

### Technical Implementation
- Built in Java
- Used in the leek-wars-generator project
- Developed by Dawyde & Pilow between 2012-2022

## Available Documentation Resources

### Primary Sources
1. Official Leek Wars website help documentation
2. Game encyclopedia entries
3. GitHub repositories (leek-wars/leekscript)
4. Community forums and tutorials

### Documentation Links
- https://leekwars.com/
- https://leekwars.com/encyclopedia/en/LeekScript
- https://github.com/leek-wars/leekscript
- https://leekwars.com/encyclopedia/en/LeekScript_Cheat_Sheet
- https://leekwars.com/encyclopedia/en/Standard_functions

## Project Structure

### Core Components
1. **Environment Interface**: Bridge between RL agents and LeekWars game state
2. **LeekScript Interpreter**: Execute agent code in the game environment
3. **Game State Representation**: Convert game state to RL observations
4. **Action Space Definition**: Map RL actions to LeekWars commands
5. **Reward Function Design**: Define reward signals for training

### Implementation Strategy
1. Create a wrapper around the existing LeekScript engine
2. Implement observation and action spaces compatible with RL frameworks
3. Develop game state serialization/deserialization
4. Build reward calculation mechanisms
5. Create training and evaluation pipelines

## Next Steps

1. **Research**: Continue gathering more detailed LeekScript documentation
2. **Implementation**: Begin building the core RL environment interface
3. **Tooling**: Create utilities for parsing and processing LeekScript code
4. **Testing**: Establish baseline environments for training agents