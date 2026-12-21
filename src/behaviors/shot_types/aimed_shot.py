from collections.abc import Callable
from math import atan2, radians

import pygame

from ..move_types import StraightMove
from .shot_type import BulletSpec, CooldownShotType


class AimedShot(CooldownShotType):
    """Dispara una o varias balas en abanico apuntando hacia una posición objetivo."""

    def __init__(
        self,
        bullet_sprite: pygame.Surface,
        target_pos: Callable[[], tuple[float, float]],
        speed: float,
        count: int = 1,
        spread: float = 0.0,
        cooldown: float = 1.2,
        *,
        degrees: bool = True,
        from_player: bool = False,
    ) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self._target_pos = target_pos
        self.speed = speed
        self.count = max(1, count)
        self.spread_rad = radians(spread) if degrees else spread
        self.from_player = from_player

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        tx, ty = self._target_pos()
        aim_angle = atan2(ty - y, tx - x)

        if self.count == 1:
            angles = [aim_angle]
        else:
            start = aim_angle - self.spread_rad / 2
            step = self.spread_rad / (self.count - 1)
            angles = [start + step * i for i in range(self.count)]

        return [
            BulletSpec(
                x,
                y,
                self.bullet_sprite,
                StraightMove(angle, self.speed),
                from_player=self.from_player,
            )
            for angle in angles
        ]
