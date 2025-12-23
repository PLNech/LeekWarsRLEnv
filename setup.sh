#!/bin/bash

# LeekWars RL Environment Setup Script

echo "Setting up LeekWars RL Environment..."

# Create directory structure
mkdir -p libs
mkdir -p src
mkdir -p docs

echo "Directory structure created."

echo "Setup complete. To initialize submodules, run:"
echo "git submodule add https://github.com/leek-wars/leekscript.git libs/leekscript"
echo "git submodule add https://github.com/leek-wars/leek-wars-generator.git libs/leek-wars-generator"
echo "git submodule add https://github.com/leek-wars/leekscript-next.git libs/leekscript-next"
echo "git submodule add https://github.com/leek-wars/leek-wars-generator-next.git libs/leek-wars-generator-next"
echo "git submodule update --init --recursive"