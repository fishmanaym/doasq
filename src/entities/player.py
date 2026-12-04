from math import sqrt

import pygame
from core.game_context import GameContext

from entities.entity import Entity


class Player(Entity):
    SQRT_2 = sqrt(2)

    def __init__(
        self,
        context: GameContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        lives=3,
        movement_speed=400,
    ) -> None:
        super().__init__(context, x, y, sprite)
        self.lives = lives
        self.default_movement_speed = movement_speed
        self.movement_speed = movement_speed
        self.focused = False

    def move(self, direction) -> None:
        movement = self.movement_speed * self.context.dt
        if self.focused:
            movement /= 2
        if direction[0] * direction[1] != 0:
            movement /= self.SQRT_2
        self.__move_horizontal(movement * direction[0])
        self.__move_vertical(movement * direction[1])

    def __move_horizontal(self, movement: float) -> None:
        self.x = min(
            max(0, self.x + movement), self.context.screen.width - self.sprite.width
        )

    def __move_vertical(self, movement: float) -> None:
        self.y = min(
            max(0, self.y + movement), self.context.screen.height - self.sprite.height
        )
