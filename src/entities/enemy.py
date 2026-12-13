from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from entities.entity import Entity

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

    @property
    def is_alive(self) -> bool:
        in_bounds = 0 <= self.x <= 1280 and 0 <= self.y <= 720
        if in_bounds:
            self._has_entered_screen = True
        return self.hp > 0 and (in_bounds or not self._has_entered_screen)

    def act(self) -> None:
        self.x, self.y = self.__move((self.x, self.y), self.context.dt)

        """Se obtiene el tiempo actual en segundos."""
        current_time = pygame.time.get_ticks() / 1000.0

        """Se crea el disparo pasando la posición, timepo y contexto."""
        new_bullet = self.__shoot(self.x, self.y, current_time, self.context)

        if new_bullet:
            self.context.entity_manager.add_bullet(new_bullet)
