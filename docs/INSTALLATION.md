# LeekWars RL Environment - Requirements

## Software Requirements

### Core Dependencies
- Python 3.7+
- NumPy
- Make (for building components)

### Build Requirements
- C++ compiler (for building LeekScript components)
- LLVM 8.0.0 (required by LeekScript)
- GNU MP library (required by LeekScript)
- JSON for Modern C++ (included as submodule)

## Installation Steps

### 1. Install System Dependencies
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install build-essential llvm-8-dev libmpfr-dev libgmp-dev

# CentOS/RHEL/Fedora
sudo yum groupinstall "Development Tools"
sudo yum install llvm-devel mpfr-devel gmp-devel

# macOS
brew install llvm mpfr gmp
```

### 2. Clone and Setup Project
```bash
git clone https://github.com/leek-wars/leekwars-rl-env.git
cd leekwars-rl-env
git submodule update --init --recursive
```

### 3. Build Components
```bash
# Build LeekScript compiler
cd libs/leekscript-next
make

# Build fight generator
cd ../leek-wars-generator-next
make
```

### 4. Install Python Dependencies
```bash
pip install numpy
```

## Project Structure

```
leekwars-rl-env/
├── docs/                    # Documentation
├── libs/                    # Submodules
│   ├── leekscript-next/     # LeekScript compiler
│   ├── leek-wars-generator-next/ # Fight generator
│   └── ... (other repos)
├── src/                     # Source code
│   ├── leek_env.py          # Main RL environment
│   └── basic_bot.leek       # Sample bot
├── tests/                   # Test files
└── requirements.txt         # Python dependencies
```

## Environment Variables

Set these environment variables for proper operation:

```bash
export LEEKSCRIPT_PATH="/path/to/leekwars-rl-env/libs/leekscript-next/build/leekscript"
export GENERATOR_PATH="/path/to/leekwars-rl-env/libs/leek-wars-generator-next/build/leek-wars-generator"
```

## Testing

Run the basic environment test:
```bash
python src/leek_env.py
```

This should output a sample fight simulation with observation/action spaces defined.