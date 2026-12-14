from math import radians

import pygame

from core.game_context import GameContext
from entities.bullet import Bullet

from ..move_types import StraightMove
from .shot_type import ShotType


class SpreadShot(ShotType):
    """Dispara varias balas formando un abanico."""

    def __init__(
        self,
        bullet_sprite: pygame.Surface,
        speed: float,
        count: int = 5,
        spread: float = 60.0,
        base_angle: float = 90.0,
        cooldown: float = 1.2,
        *,
        degrees: bool = True,
        from_player: bool = False,
    ) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.speed = speed
        self.count = max(1, count)
        self.spread_rad = radians(spread) if degrees else spread
        self.base_rad = radians(base_angle) if degrees else base_angle
        self.from_player = from_player

    def __call__(
        self, x: float, y: float, current_time: float, context: GameContext
    ) -> list[Bullet]:

        if not self.can_shoot(current_time):
            return []

        self.last_shot_time = current_time

        if self.count == 1:
            angles = [self.base_rad]
        else:
            start = self.base_rad - self.spread_rad / 2
            step = self.spread_rad / (self.count - 1)

            angles = [start + step * i for i in range(self.count)]

        bullets = []
        for angle in angles:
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
