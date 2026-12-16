from abc import ABC, abstractmethod
from math import pi, radians

import pygame

from core.game_context import GameContext
from entities.bullet import Bullet

from .move_types import StraightMove


class ShotType(ABC):
    """Clase base para todos los tipos de disparo."""

    def __init__(self, cooldown: float) -> None:
        self.cooldown = cooldown
        self.last_shot_time: float | None = None

    def can_shoot(self, current_time: float) -> bool:
        if self.last_shot_time is None:
            return True

        return current_time - self.last_shot_time >= self.cooldown

    @abstractmethod
    def __call__(self, x: float, y: float, current_time: float, context: GameContext) -> list[Bullet]:
        pass


class NoShot(ShotType):

    def __init__(self) -> None:
        super().__init__(float("inf"))

    def can_shoot(self, current_time: float) -> bool:
        return False

    def __call__(self, x: float, y: float, current_time: float, context: GameContext) -> list[Bullet]:
        return []


class BasicShot(ShotType):
    """Dispara una bala en línea recta."""

    def __init__(self, bullet_sprite: pygame.Surface, angle: float, speed: float, cooldown: float = 1.0,
                  *, degrees: bool = False, from_player: bool = False) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.angle_rad = radians(angle) if degrees else angle
        self.speed = speed
        self.from_player = from_player

    def __call__(self, x: float, y: float, current_time: float, context: GameContext) -> list[Bullet]:
        if not self.can_shoot(current_time):
            return []

        self.last_shot_time = current_time

        move = StraightMove(self.angle_rad, self.speed)

        return [Bullet(context, x, y, self.bullet_sprite, move, from_player=self.from_player)]


class SpreadShot(ShotType):
    """Dispara varias balas formando un abanico."""

    def __init__(self, bullet_sprite: pygame.Surface, speed: float, count: int = 5, spread: float = 60.0,
                 base_angle: float = 90.0, cooldown: float = 1.2, *, degrees: bool = True, from_player: bool = False) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.speed = speed
        self.count = max(1, count)
        self.spread_rad = radians(spread) if degrees else spread
        self.base_rad = radians(base_angle) if degrees else base_angle
        self.from_player = from_player

    def __call__(self, x: float, y: float, current_time: float, context: GameContext) -> list[Bullet]:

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
            bullets.append(Bullet(context, x, y, self.bullet_sprite, move, from_player=self.from_player))

        return bullets


class RadialShot(ShotType):
    """Dispara balas distribuidas uniformemente en 360 grados."""

    def __init__(self, bullet_sprite: pygame.Surface, speed: float, count: int = 8, cooldown: float = 2.0,
                 *, offset: float = 0.0, degrees: bool = True, from_player: bool = False) -> None:
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.speed = speed
        self.count = max(1, count)
        self.offset_rad = radians(offset) if degrees else offset
        self.from_player = from_player

    def __call__(self, x: float, y: float, current_time: float, context: GameContext) -> list[Bullet]:

        if not self.can_shoot(current_time):
            return []

        self.last_shot_time = current_time

        bullets = []
        for i in range(self.count):
            angle = self.offset_rad + (2 * pi * i / self.count)
            move = StraightMove(angle, self.speed)
            bullets.append(Bullet(context, x, y, self.bullet_sprite, move, from_player=self.from_player))

        return bullets
