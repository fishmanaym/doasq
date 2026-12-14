from math import pi, radians

import pygame

from core.game_context import GameContext
from entities.bullet import Bullet

from ..move_types import StraightMove
from .shot_type import ShotType


class RadialShot(ShotType):
    """Dispara balas distribuidas uniformemente en 360 grados."""

    def __init__(
        self,
        bullet_sprite: pygame.Surface,
        speed: float,
        count: int = 8,
        cooldown: float = 2.0,
        *,
        offset: float = 0.0,
        degrees: bool = True,
        from_player: bool = False,
    ) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.speed = speed
        self.count = max(1, count)
        self.offset_rad = radians(offset) if degrees else offset
        self.from_player = from_player

    def __call__(
        self, x: float, y: float, current_time: float, context: GameContext
    ) -> list[Bullet]:

        if not self.can_shoot(current_time):
            return []

        self.last_shot_time = current_time

        bullets = []
        for i in range(self.count):
            angle = self.offset_rad + (2 * pi * i / self.count)
            move = StraightMove(angle, self.speed)
            bullets.append(
                Bullet(
                    context,
                    x,
                    y,
                    self.bullet_sprite,
                    move,
                    from_player=self.from_player,
                )
            )

        return bullets
