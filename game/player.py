"""Player movement and rendering logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import pygame

from . import constants
from .world import World


Direction = Tuple[int, int]


@dataclass
class Player:
    world: World
    tile_pos: Tuple[int, int]
    facing: Direction = (0, 1)

    def __post_init__(self) -> None:
        self.pixel_pos = pygame.Vector2(
            self.tile_pos[0] * constants.TILE_SIZE,
            self.tile_pos[1] * constants.TILE_SIZE,
        )
        self.target_pos = self.pixel_pos.copy()
        self.speed = 6 * constants.TILE_SIZE  # pixels per second
        self.is_moving = False
        self._step_finished = False

    def _poll_input(self) -> Optional[Direction]:
        keys = pygame.key.get_pressed()
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        up = keys[pygame.K_UP] or keys[pygame.K_w]
        if right and not left:
            return (1, 0)
        if left and not right:
            return (-1, 0)
        if down and not up:
            return (0, 1)
        if up and not down:
            return (0, -1)
        return None

    def start_move(self, direction: Direction) -> None:
        new_tile = (self.tile_pos[0] + direction[0], self.tile_pos[1] + direction[1])
        self.facing = direction
        if not self.world.is_walkable(new_tile):
            return
        self.tile_pos = new_tile
        self.target_pos = pygame.Vector2(new_tile[0] * constants.TILE_SIZE, new_tile[1] * constants.TILE_SIZE)
        self.is_moving = True
        self._step_finished = False

    def update(self, dt: float) -> None:
        if not self.is_moving:
            direction = self._poll_input()
            if direction:
                self.start_move(direction)
        if self.is_moving:
            direction_vec = self.target_pos - self.pixel_pos
            distance = direction_vec.length()
            if distance == 0:
                self.pixel_pos = self.target_pos
                self.is_moving = False
                self._step_finished = True
            else:
                step = self.speed * dt
                if step >= distance:
                    self.pixel_pos = self.target_pos
                    self.is_moving = False
                    self._step_finished = True
                else:
                    direction_vec.normalize_ip()
                    self.pixel_pos += direction_vec * step

    def draw(self, screen: pygame.Surface) -> None:
        rect = pygame.Rect(
            int(self.pixel_pos.x),
            int(self.pixel_pos.y),
            constants.TILE_SIZE,
            constants.TILE_SIZE,
        )
        pygame.draw.rect(screen, pygame.Color("#FFD166"), rect)
        eye_offset = pygame.Vector2(self.facing[0] * 3, self.facing[1] * 3)
        eye_center = pygame.Vector2(rect.center) + eye_offset
        pygame.draw.circle(screen, constants.COLOR_BLACK, eye_center, 2)
        # Draw a subtle shadow to enhance visibility
        shadow = pygame.Surface((constants.TILE_SIZE, constants.TILE_SIZE // 3), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
        screen.blit(
            shadow,
            (
                rect.centerx - shadow.get_width() // 2,
                rect.bottom - shadow.get_height() // 2,
            ),
        )

    def step_complete(self) -> bool:
        if self._step_finished:
            self._step_finished = False
            return True
        return False

    def current_tile(self) -> Tuple[int, int]:
        return (
            int(self.pixel_pos.x // constants.TILE_SIZE),
            int(self.pixel_pos.y // constants.TILE_SIZE),
        )

    def warp_to(self, tile_pos: Tuple[int, int]) -> None:
        self.tile_pos = tile_pos
        self.pixel_pos = pygame.Vector2(tile_pos[0] * constants.TILE_SIZE, tile_pos[1] * constants.TILE_SIZE)
        self.target_pos = self.pixel_pos.copy()
        self.is_moving = False
        self._step_finished = False
