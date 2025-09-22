"""Minimal particle helpers for screen feedback."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pygame

from . import constants


@dataclass
class FloatingText:
    text: str
    position: pygame.Vector2
    lifetime: float = 1.2
    velocity: pygame.Vector2 = pygame.Vector2(0, -20)
    alpha: int = 255

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alpha = 0
            return
        self.position += self.velocity * dt
        self.alpha = max(0, int((self.lifetime / 1.2) * 255))

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        if self.alpha <= 0:
            return
        text_surface = font.render(self.text, True, constants.COLOR_MENU_TEXT)
        text_surface.set_alpha(self.alpha)
        rect = text_surface.get_rect(center=(int(self.position.x), int(self.position.y)))
        surface.blit(text_surface, rect)

    def alive(self) -> bool:
        return self.alpha > 0


class ParticleSystem:
    def __init__(self) -> None:
        self.floating_texts: List[FloatingText] = []
        self.font = constants.load_font(10)

    def add_text(self, text: str, position: Tuple[float, float]) -> None:
        self.floating_texts.append(FloatingText(text, pygame.Vector2(position)))

    def update(self, dt: float) -> None:
        for text in list(self.floating_texts):
            text.update(dt)
            if not text.alive():
                self.floating_texts.remove(text)

    def draw(self, surface: pygame.Surface) -> None:
        for text in self.floating_texts:
            text.draw(surface, self.font)
