"""Map logic and overworld rendering."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable, Tuple

import pygame

from . import constants


@dataclass(frozen=True)
class Tile:
    color: pygame.Color
    walkable: bool = True
    encounter_rate: float = 0.0


TILESET = {
    ".": Tile(constants.COLOR_GRASS, True, 0.05),
    ",": Tile(constants.COLOR_DEEP_GRASS, True, 0.12),
    "#": Tile(constants.COLOR_TREE, False, 0.0),
    "~": Tile(constants.COLOR_WATER, False, 0.0),
    ":": Tile(constants.COLOR_DIRT, True, 0.0),
}

MAP_DATA = [
    "####################",
    "#...,,,,,,,,,,....##",
    "#..,,,,~~~~,,,....##",
    "#..,,~~~~~~,,....,##",
    "#....,,~~~~,,....,##",
    "#:::::,,~~,,:::::,##",
    "#:::::,,,,,,:::::,##",
    "#:::::,,..,,:::::,##",
    "#:::::,,..,,:::::,##",
    "#:::::,,,,,,:::::,##",
    "#:::::,,,,,,:::::,##",
    "#:::::,,,,,,:::::,##",
    "#....,,,,,,,,....,##",
    "#....,,,,,,,,....,##",
    "####################",
]


class World:
    """Handles overworld tile logic and rendering."""

    def __init__(self) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        for y, row in enumerate(MAP_DATA):
            for x, char in enumerate(row):
                tile = TILESET.get(char, TILESET["#"])
                rect = pygame.Rect(x * constants.TILE_SIZE, y * constants.TILE_SIZE, constants.TILE_SIZE, constants.TILE_SIZE)
                screen.fill(tile.color, rect)
                if char in {".", ","}:
                    highlight = pygame.Surface((constants.TILE_SIZE, constants.TILE_SIZE), pygame.SRCALPHA)
                    highlight.fill((255, 255, 255, 30 if char == "," else 15))
                    screen.blit(highlight, rect)

    @staticmethod
    def map_size() -> Tuple[int, int]:
        return constants.MAP_WIDTH, constants.MAP_HEIGHT

    @staticmethod
    def is_walkable(tile_pos: Tuple[int, int]) -> bool:
        x, y = tile_pos
        if x < 0 or y < 0:
            return False
        if y >= len(MAP_DATA) or x >= len(MAP_DATA[y]):
            return False
        tile = TILESET.get(MAP_DATA[y][x], TILESET["#"])
        return tile.walkable

    @staticmethod
    def encounter_rate(tile_pos: Tuple[int, int]) -> float:
        x, y = tile_pos
        if y < 0 or y >= len(MAP_DATA) or x < 0 or x >= len(MAP_DATA[y]):
            return 0.0
        tile = TILESET.get(MAP_DATA[y][x], TILESET["#"])
        return tile.encounter_rate

    @staticmethod
    def should_trigger_encounter(tile_pos: Tuple[int, int]) -> bool:
        rate = World.encounter_rate(tile_pos)
        if rate <= 0.0:
            return False
        return random.random() < rate

    @staticmethod
    def spawn_point() -> Tuple[int, int]:
        return 2, 2

    def tiles(self) -> Iterable[Tuple[int, int, str]]:
        for y, row in enumerate(MAP_DATA):
            for x, char in enumerate(row):
                yield x, y, char
