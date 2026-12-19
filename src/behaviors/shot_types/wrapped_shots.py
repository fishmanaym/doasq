import random
from collections.abc import Sequence

from pygame import Surface

from .shot_type import BulletSpec, ShotType


class RandomSpriteShot(ShotType):
    """Reemplaza el sprite de cada bala generada por uno aleatorio de la secuencia."""

    def __init__(self, shot_type: ShotType, sprites: Sequence[Surface]) -> None:
        self._shot_type = shot_type
        self._sprites = list(sprites)

    def _can_shoot(self, current_time: float) -> bool:
        return self._shot_type._can_shoot(current_time)

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        raise NotImplementedError("RandomSpriteShot delegates directly in __call__")

    def __call__(self, x: float, y: float, current_time: float) -> list[BulletSpec]:
        return [
            spec._replace(sprite=random.choice(self._sprites))
            for spec in self._shot_type(x, y, current_time)
        ]


class AlternatingShot(ShotType):
    """Alterna secuencialmente entre varios tipos de disparo en cada ciclo."""

    def __init__(self, shot_types: Sequence[ShotType], cooldown: float = 1.0) -> None:
        super().__init__(cooldown)
        self._shot_types = list(shot_types)
        if not self._shot_types:
            raise ValueError("AlternatingShot requires at least one ShotType")
        self._index = 0

    def _shoot(self, x: float, y: float) -> list[BulletSpec]:
        shot = self._shot_types[self._index]
        self._index = (self._index + 1) % len(self._shot_types)
        return shot._shoot(x, y)
