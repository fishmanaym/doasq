from math import pi, radians

import pygame

from ..move_types import CurvingMove, MoveType, StraightMove
from .shot_type import BulletSpec, CooldownShotType


class SpiralShot(CooldownShotType):
    """Dispara balas en espiral rotando el ángulo en cada disparo."""

    def __init__(
        self,
        bullet_sprite: pygame.Surface,
        speed: float,
        count: int = 4,
        angle_step: float = 15.0,
        cooldown: float = 0.25,
        *,
        offset: float = 0.0,
        bullet_angular_speed: float = 0.0,
        degrees: bool = True,
        from_player: bool = False,
    ) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.speed = speed
        self.count = max(1, count)
        self.angle_step_rad = radians(angle_step) if degrees else angle_step
        self._current_angle = radians(offset) if degrees else offset
        self.bullet_angular_speed_rad = (
            radians(bullet_angular_speed) if degrees else bullet_angular_speed
        )
        self.from_player = from_player

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        bullets = []
        for i in range(self.count):
            angle = self._current_angle + (2 * pi * i / self.count)
            move: MoveType
            if self.bullet_angular_speed_rad != 0.0:
                move = CurvingMove(angle, self.speed, self.bullet_angular_speed_rad)
            else:
                move = StraightMove(angle, self.speed)
            bullets.append(
                BulletSpec(
                    x,
                    y,
                    self.bullet_sprite,
                    move,
                    from_player=self.from_player,
                )
            )

        self._current_angle = (self._current_angle + self.angle_step_rad) % (2 * pi)
        return bullets
