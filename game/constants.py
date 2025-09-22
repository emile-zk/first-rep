"""Global constants and helper utilities for the Retro Creature Adventure game."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

import pygame

# Display ---------------------------------------------------------------------
WINDOW_SCALE = 3
TILE_SIZE = 16
MAP_WIDTH = 20
MAP_HEIGHT = 15

INTERNAL_WIDTH = MAP_WIDTH * TILE_SIZE
INTERNAL_HEIGHT = MAP_HEIGHT * TILE_SIZE
WINDOW_SIZE = (INTERNAL_WIDTH * WINDOW_SCALE, INTERNAL_HEIGHT * WINDOW_SCALE)
FPS = 60

# Colors ----------------------------------------------------------------------
COLOR_BLACK = pygame.Color("#0B0B0B")
COLOR_WHITE = pygame.Color("#F5F5F5")
COLOR_GRASS = pygame.Color("#3BB273")
COLOR_DEEP_GRASS = pygame.Color("#2C8A55")
COLOR_WATER = pygame.Color("#3C91E6")
COLOR_DIRT = pygame.Color("#A5673F")
COLOR_TREE = pygame.Color("#2F5233")
COLOR_SKY = pygame.Color("#7FB7BE")
COLOR_MENU_BG = pygame.Color(28, 28, 36, 220)
COLOR_MENU_SELECTED = pygame.Color("#F7B32B")
COLOR_MENU_TEXT = pygame.Color("#F9F9F9")
COLOR_HP_BACK = pygame.Color(45, 45, 58)
COLOR_HP_FILL = pygame.Color("#E63946")
COLOR_HP_PLAYER = pygame.Color("#06D6A0")

# Audio -----------------------------------------------------------------------
@dataclass(frozen=True)
class Tone:
    frequency: float
    duration: float

    def to_sound(self, sample_rate: int = 44100) -> pygame.mixer.Sound:
        """Generate a simple sine-wave sound for the tone."""

        count = int(sample_rate * self.duration)
        buf = bytearray()
        volume = 0.4
        for n in range(count):
            value = math.sin(2.0 * math.pi * self.frequency * (n / sample_rate))
            sample = int(value * volume * 32767)
            buf += sample.to_bytes(2, byteorder="little", signed=True)
        return pygame.mixer.Sound(buffer=bytes(buf))

TONE_ENCOUNTER = Tone(523.25, 0.25)
TONE_ATTACK = Tone(659.25, 0.2)
TONE_HEAL = Tone(392.0, 0.25)
TONE_RUN = Tone(329.63, 0.2)
TONE_DEFEAT = Tone(196.0, 0.4)

# Audio helper ----------------------------------------------------------------


def play_tone(tone: Tone) -> None:
    try:
        tone.to_sound().play()
    except pygame.error:
        pass

# Fonts -----------------------------------------------------------------------

def load_font(size: int) -> pygame.font.Font:
    """Load the default pygame font at a given size."""

    return pygame.font.Font(pygame.font.get_default_font(), size)


# Utility ---------------------------------------------------------------------

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(value, max_value))


Vec2 = Tuple[int, int]
