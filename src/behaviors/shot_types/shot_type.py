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
    """Interfaz base para todos los tipos de disparo."""

    @abstractmethod
    def can_shoot(self, current_time: float) -> bool:
        pass

    @abstractmethod
    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        pass


class CooldownShotType(ShotType):
    """Tipo de disparo con enfriamiento entre ráfagas."""

    def __init__(self, cooldown: float) -> None:
        self._cooldown = cooldown
        self._last_shot_time: float | None = None

    def can_shoot(self, current_time: float) -> bool:
        if self._last_shot_time is None:
            return True

        return current_time - self._last_shot_time >= self._cooldown

    @abstractmethod
    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        """Genera las balas del patrón."""

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        if not self.can_shoot(current_time):
            return []

        self._last_shot_time = current_time
        return self._shoot(x, y)


class NoShot(ShotType):
    def can_shoot(self, current_time: float) -> bool:
        return False

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        return []


class CombinedShot(ShotType):
    def __init__(self, *shot_types: ShotType) -> None:
        self._shot_types = shot_types

    def can_shoot(self, current_time: float) -> bool:
        return any(shot_type.can_shoot(current_time) for shot_type in self._shot_types)

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        return [item for shot_type in self._shot_types for item in shot_type(x, y, current_time)]
