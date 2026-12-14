from math import radians

import pygame

from ..move_types import StraightMove
from .shot_type import BulletSpec, ShotType


class StraightShot(ShotType):
    """Dispara una bala en línea recta."""

    def __init__(
        self,
        bullet_sprite: pygame.Surface,
        angle: float,
        speed: float,
        cooldown: float = 1.0,
        *,
        degrees: bool = False,
        from_player: bool = False,
    ) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.angle_rad = radians(angle) if degrees else angle
        self.speed = speed
        self.from_player = from_player

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        if not self.can_shoot(current_time):
            return []

        self.last_shot_time = current_time

        move = StraightMove(self.angle_rad, self.speed)

        return [
            BulletSpec(
                x, y, self.bullet_sprite, move, from_player=self.from_player
            )
        ]
