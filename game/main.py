"""Game entry point tying together world exploration and battles."""

from __future__ import annotations

import random
from typing import Optional

import pygame

from . import constants
from .battle import Battle, BattleResult
from .particles import ParticleSystem
from .player import Player
from .world import World


def create_window() -> tuple[pygame.Surface, pygame.Surface]:
    screen = pygame.display.set_mode(constants.WINDOW_SIZE)
    pygame.display.set_caption("Retro Creature Adventure")
    internal_surface = pygame.Surface((constants.INTERNAL_WIDTH, constants.INTERNAL_HEIGHT))
    return screen, internal_surface


def main() -> None:
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        # Audio may not be available in all environments; continue silently.
        pass

    clock = pygame.time.Clock()
    screen, internal = create_window()
    world = World()
    player = Player(world, world.spawn_point())
    particles = ParticleSystem()
    battle: Optional[Battle] = None
    grass_timer = 0.0

    running = True
    while running:
        dt = clock.tick(constants.FPS) / 1000.0
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        internal.fill(constants.COLOR_SKY)
        world.draw(internal)

        if battle is None:
            player.update(dt)
            if player.step_complete():
                tile = player.current_tile()
                if World.should_trigger_encounter(tile):
                    battle = Battle()
                    particles.add_text("!", (player.pixel_pos.x + 8, player.pixel_pos.y - 4))
                    constants.play_tone(constants.TONE_ENCOUNTER)
            grass_timer += dt
            if grass_timer > 0.2:
                if World.encounter_rate(player.current_tile()) > 0:
                    offset = random.uniform(-2, 2)
                    particles.add_text("rustle", (player.pixel_pos.x + 8 + offset, player.pixel_pos.y + 4))
                grass_timer = 0.0
        else:
            for event in events:
                battle.process_event(event)
            battle.update(dt)
            if battle.is_finished():
                outcome = battle.outcome()
                if outcome == BattleResult.LOST:
                    # Reset player to spawn with full health.
                    player.warp_to(world.spawn_point())
                    particles.add_text("Recovered", (player.pixel_pos.x + 10, player.pixel_pos.y - 6))
                battle = None

        particles.update(dt)
        player.draw(internal)
        particles.draw(internal)
        if battle is not None:
            battle.draw(internal)

        scaled = pygame.transform.scale(internal, constants.WINDOW_SIZE)
        screen.blit(scaled, (0, 0))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
