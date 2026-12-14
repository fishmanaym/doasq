from abc import ABC, abstractmethod
from typing import NamedTuple

import pygame

from ..move_types import MoveType


class BulletSpec(NamedTuple):
    x: float
    y: float
    sprite: pygame.Surface
    move_type: MoveType
    from_player: bool = False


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
    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        pass


class NoShot(ShotType):
    def __init__(self) -> None:
        super().__init__(float("inf"))

    def can_shoot(self, current_time: float) -> bool:
        return False

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        return []
