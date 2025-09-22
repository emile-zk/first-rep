# Retro Creature Adventure

This repository contains a simple top-down creature-catching RPG prototype inspired by classic handheld monster-training games. It is implemented in Python using `pygame` and provides a lightweight sandbox for experimenting with overworld exploration and turn-based battles.

## Features

- Tile-based overworld with smooth movement and collision.
- Random encounters while walking through tall grass.
- Basic turn-based battle loop with Attack, Heal, and Run options.
- Simple particle-style effects and audio cues using the pygame mixer.

## Requirements

- Python 3.10+
- `pygame`

Install the dependency with:

```bash
python -m pip install -r requirements.txt
```

## Running the game

```bash
python -m game
```

Use the arrow keys or WASD to move the trainer around the map. Press `Enter` to confirm battle actions. The goal is to defeat wild creatures or run away before your health is depleted.

## Project structure

```
.
├── README.md
├── requirements.txt
└── game
    ├── __init__.py
    ├── battle.py
    ├── constants.py
    ├── main.py
    ├── particles.py
    ├── player.py
    └── world.py
```

- `game/constants.py` — global settings shared across modules.
- `game/world.py` — map and overworld rendering logic.
- `game/player.py` — player movement and animation state.
- `game/battle.py` — simple turn-based battle interface.
- `game/particles.py` — small helper for sprite flashes and floating text.
- `game/main.py` — entry point tying everything together.

Feel free to expand the map, add new actions, or integrate art and sound assets to customize the experience.
