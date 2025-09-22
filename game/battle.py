"""Turn-based battle encounter."""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from enum import Enum, auto
from typing import Deque, List

import pygame

from . import constants


class BattleResult(Enum):
    ONGOING = auto()
    WON = auto()
    LOST = auto()
    ESCAPED = auto()


@dataclass
class Combatant:
    name: str
    max_hp: int
    hp: int

    def take_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    def is_defeated(self) -> bool:
        return self.hp <= 0


class Battle:
    """Simple battle controller with menu interaction."""

    def __init__(self) -> None:
        self.player = Combatant("Scout", 30, 30)
        self.enemy = Combatant("Mossling", random.randint(18, 25), 0)
        self.enemy.hp = self.enemy.max_hp
        self.selected = 0
        self.options = ["Attack", "Heal", "Run"]
        self.messages: Deque[str] = deque(["A wild Mossling appeared!"])
        self.result = BattleResult.ONGOING
        self.message_timer = 0.0
        self.typing_index = 0
        self.typing_speed = 60  # characters per second
        self.font = constants.load_font(12)
        self.big_font = constants.load_font(16)
        self.message_font = constants.load_font(14)

    def reset_typing(self) -> None:
        self.message_timer = 0.0
        self.typing_index = 0

    def process_event(self, event: pygame.event.Event) -> None:
        if self.result != BattleResult.ONGOING:
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
                constants.play_tone(constants.TONE_RUN)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
                constants.play_tone(constants.TONE_RUN)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.execute_option(self.selected)

    def execute_option(self, index: int) -> None:
        if self.result != BattleResult.ONGOING:
            return
        option = self.options[index]
        if option == "Attack":
            dmg = random.randint(6, 10)
            self.enemy.take_damage(dmg)
            constants.play_tone(constants.TONE_ATTACK)
            self.messages.append(f"Scout used Quick Slash! {self.enemy.name} took {dmg} damage.")
            if self.enemy.is_defeated():
                self.result = BattleResult.WON
                self.messages.append(f"{self.enemy.name} fainted! You win.")
                constants.play_tone(constants.TONE_HEAL)
            else:
                self.enemy_turn()
        elif option == "Heal":
            amount = random.randint(6, 9)
            self.player.heal(amount)
            constants.play_tone(constants.TONE_HEAL)
            self.messages.append(f"Scout used Herbs! Restored {amount} HP.")
            self.enemy_turn()
        elif option == "Run":
            constants.play_tone(constants.TONE_RUN)
            if random.random() < 0.5:
                self.result = BattleResult.ESCAPED
                self.messages.append("You successfully fled!")
            else:
                self.messages.append("Couldn't escape!")
                self.enemy_turn()
        self.reset_typing()

    def enemy_turn(self) -> None:
        if self.result != BattleResult.ONGOING:
            return
        dmg = random.randint(4, 8)
        self.player.take_damage(dmg)
        self.messages.append(f"{self.enemy.name} used Tackle! You took {dmg} damage.")
        constants.play_tone(constants.TONE_ENCOUNTER)
        if self.player.is_defeated():
            self.result = BattleResult.LOST
            self.messages.append("You fainted! You black out...")
            constants.play_tone(constants.TONE_DEFEAT)

    def update(self, dt: float) -> None:
        if not self.messages:
            return
        self.message_timer += dt
        characters = int(self.message_timer * self.typing_speed)
        self.typing_index = min(len(self.messages[0]), characters)
        if self.typing_index == len(self.messages[0]) and self.message_timer > 1.2:
            if self.messages:
                self.messages.popleft()
                self.reset_typing()

    def draw(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        # Enemy panel
        enemy_panel = pygame.Rect(16, 16, surface.get_width() - 32, 80)
        pygame.draw.rect(surface, constants.COLOR_MENU_BG, enemy_panel)
        pygame.draw.rect(surface, constants.COLOR_MENU_SELECTED, enemy_panel, 2)
        enemy_name = self.big_font.render(self.enemy.name, True, constants.COLOR_MENU_TEXT)
        surface.blit(enemy_name, (enemy_panel.x + 12, enemy_panel.y + 8))
        self._draw_hp_bar(surface, self.enemy, (enemy_panel.x + 12, enemy_panel.y + 40), constants.COLOR_HP_FILL)

        # Player panel
        player_panel = pygame.Rect(16, surface.get_height() - 140, surface.get_width() - 32, 120)
        pygame.draw.rect(surface, constants.COLOR_MENU_BG, player_panel)
        pygame.draw.rect(surface, constants.COLOR_MENU_SELECTED, player_panel, 2)
        player_name = self.big_font.render(self.player.name, True, constants.COLOR_MENU_TEXT)
        surface.blit(player_name, (player_panel.x + 12, player_panel.y + 8))
        self._draw_hp_bar(surface, self.player, (player_panel.x + 12, player_panel.y + 40), constants.COLOR_HP_PLAYER)

        # Options
        for idx, option in enumerate(self.options):
            label = f"> {option}" if idx == self.selected else f"  {option}"
            color = constants.COLOR_MENU_SELECTED if idx == self.selected else constants.COLOR_MENU_TEXT
            text = self.font.render(label, True, color)
            surface.blit(text, (player_panel.x + 32, player_panel.y + 70 + idx * 20))

        # Messages
        if self.messages:
            message_panel = pygame.Rect(16, player_panel.y - 80, surface.get_width() - 32, 70)
            pygame.draw.rect(surface, constants.COLOR_MENU_BG, message_panel)
            pygame.draw.rect(surface, constants.COLOR_MENU_SELECTED, message_panel, 2)
            message = self.messages[0][: self.typing_index]
            lines = self._wrap_text(message, message_panel.width - 24)
            for i, line in enumerate(lines):
                text = self.message_font.render(line, True, constants.COLOR_MENU_TEXT)
                surface.blit(text, (message_panel.x + 12, message_panel.y + 10 + i * 18))

    def _draw_hp_bar(self, surface: pygame.Surface, fighter: Combatant, pos: tuple[int, int], color: pygame.Color) -> None:
        width = 180
        back_rect = pygame.Rect(pos[0], pos[1], width, 16)
        pygame.draw.rect(surface, constants.COLOR_HP_BACK, back_rect)
        ratio = fighter.hp / fighter.max_hp if fighter.max_hp else 0
        fill_rect = pygame.Rect(pos[0], pos[1], int(width * ratio), 16)
        pygame.draw.rect(surface, color, fill_rect)
        hp_text = self.font.render(f"{fighter.hp}/{fighter.max_hp} HP", True, constants.COLOR_WHITE)
        surface.blit(hp_text, (pos[0] + 4, pos[1] - 18))

    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        words = text.split()
        lines: List[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if self.message_font.size(test)[0] <= max_width:
                current = test
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def is_finished(self) -> bool:
        return self.result != BattleResult.ONGOING and not self.messages

    def outcome(self) -> BattleResult:
        return self.result
