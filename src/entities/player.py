from __future__ import annotations

from math import sqrt
from typing import TYPE_CHECKING

import pygame

from core.game_context import GameContext

from .bullet import Bullet
from .entity import Entity

if TYPE_CHECKING:
    from behaviors.shot_types import ShotType


class Player(Entity):
    SQRT_2 = sqrt(2)

    def __init__(
        self,
        context: GameContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        shot_type: ShotType,
        lives=3,
        movement_speed=400,
        cooldown=0.5,
    ) -> None:
        super().__init__(context, x, y, sprite)
        self.lives = lives
        self.default_movement_speed = movement_speed
        self.movement_speed = movement_speed
        self.focused = False
        self.shooting = False
        self.cooldown = cooldown
        self.last_shot_time = -cooldown
        self.__shoot = shot_type
        self.invulnerable_timer = 0.0
        self.invulnerable_duration = 1.0

    def move(self, direction) -> None:
        movement = self.movement_speed * self.context.dt
        if self.focused:
            movement /= 2
        if direction[0] * direction[1] != 0:
            movement /= self.SQRT_2
        self.__move_horizontal(movement * direction[0])
        self.__move_vertical(movement * direction[1])

    def act(self) -> list[Bullet]:
        if not self.shooting:
            return []

        current_time = self.context.elapsed_time

        if current_time - self.last_shot_time < self.cooldown:
            return []

        self.last_shot_time = current_time

        top_y = self.y - self.sprite.get_height() / 2
        bullet_specs = self.__shoot(self.x, top_y, self.context.elapsed_time)
        bullets = [Bullet(self.context, *spec) for spec in bullet_specs]
        return bullets

    def __move_horizontal(self, movement: float) -> None:
        half_width = self.sprite.get_width() / 2
        min_x = half_width
        max_x = self.context.screen.get_width() - half_width
        self.x = min(max(min_x, self.x + movement), max_x)

    def __move_vertical(self, movement: float) -> None:
        half_height = self.sprite.get_height() / 2
        min_y = half_height
        max_y = self.context.screen.get_height() - half_height
        self.y = min(max(min_y, self.y + movement), max_y)

    def get_rect(self) -> pygame.Rect:
        """Hitbox centrada en la parte amarilla del lápiz."""
        width, height = self.sprite.get_size()
        hitbox_width = round(width * 0.65)
        hitbox_height = round(height * 0.42)

        offset_y = round(height * 0.05)
        rect = pygame.Rect(0, 0, hitbox_width, hitbox_height)
        rect.center = (round(self.x), round(self.y) + offset_y)
        return rect

    def update(self) -> None:
        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - self.context.dt)

    def take_damage(self, amount: int = 1) -> None:
        if self.invulnerable_timer > 0 or self.lives <= 0:
            return
        self.lives = max(0, self.lives - amount)
        self.invulnerable_timer = self.invulnerable_duration

    def draw(self) -> None:
        if self.invulnerable_timer <= 0 or int(self.invulnerable_timer / 0.08) % 2 == 0:
            super().draw()
