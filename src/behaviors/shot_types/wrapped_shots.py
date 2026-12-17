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
