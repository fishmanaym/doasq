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
        self.__cooldown = cooldown
        self.__last_shot_time: float | None = None

    def _can_shoot(self, current_time: float) -> bool:
        if self.__last_shot_time is None:
            return True

        return current_time - self.__last_shot_time >= self.__cooldown

    @abstractmethod
    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        pass

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        if not self._can_shoot(current_time):
            return []

        self.__last_shot_time = current_time
        return self._shoot(x, y)


class NoShot(ShotType):
    def __init__(self) -> None:
        super().__init__(float("inf"))

    def _can_shoot(self, current_time: float) -> bool:
        return False

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        return []


class CombinedShot(ShotType):
    def __init__(self, *shot_types: ShotType) -> None:
        self._shot_types = shot_types

    def _can_shoot(self, current_time: float) -> bool:
        return any(shot_type._can_shoot(current_time) for shot_type in self._shot_types)

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        raise NotImplementedError("CombinedShot delegates directly in __call__")

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        return [item for shot_type in self._shot_types for item in shot_type(x, y, current_time)]
