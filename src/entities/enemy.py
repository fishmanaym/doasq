from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .bullet import Bullet
from .entity import Entity

# for avoiding circular references
if TYPE_CHECKING:
    from behaviors.move_types import MoveType
    from behaviors.shot_types import ShotType
    from core import GameContext


class Enemy(Entity):
    def __init__(
        self,
        context: GameContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        hp: int,
        move_type: MoveType,
        shot_type: ShotType,
    ) -> None:
        super().__init__(context, x, y, sprite)
        self.hp = hp
        self.__move = move_type
        self.__shoot = shot_type
        self._has_entered_screen = False
        self._hit_flash_timer = 0.0
        self._hit_flash_duration = 0.25

    @property
    def is_alive(self) -> bool:
        if self.in_bounds:
            self._has_entered_screen = True
            return self.hp > 0 and self.in_bounds
        else:
            return not self._has_entered_screen

    def take_damage(self, amount: int = 1) -> None:
        if self.hp <= 0:
            return
        self.hp = max(0, self.hp - amount)
        self._hit_flash_timer = self._hit_flash_duration

    def act(self) -> list[Bullet]:
        if self._hit_flash_timer > 0:
            self._hit_flash_timer = max(0.0, self._hit_flash_timer - self.context.dt)

        self.x, self.y = self.__move((self.x, self.y), self.context.dt)
        bullet_specs = self.__shoot(self.x, self.y, self.context.elapsed_time)
        bullets = [Bullet(self.context, *spec) for spec in bullet_specs]
        return bullets

    def draw(self) -> None:
        if self._hit_flash_timer > 0 and int(self._hit_flash_timer / 0.06) % 2 == 1:
            return
        super().draw()
