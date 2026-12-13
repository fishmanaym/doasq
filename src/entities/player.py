from __future__ import annotations

from math import sqrt
from typing import TYPE_CHECKING

import pygame

from core.game_context import GameContext

from .entity import Entity

if TYPE_CHECKING:
    from behaviors.shot_types import ShotType
    
    from .bullet import Bullet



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

        return self.__shoot(self.x, self.y - self.sprite.get_height() / 2, self.context.elapsed_time, self.context)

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
