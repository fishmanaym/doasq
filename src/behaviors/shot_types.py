from abc import ABC, abstractmethod
from typing import Any
from entities.bullet import Bullet
from behaviors.move_types import MoveType
import pygame


def get_player_position():
    pass


class ShotType(ABC):
    def __init__(self, cooldown: float):
        """El parámetro cooldown mide el tiempo mínimo en segundos entre disparo y disparo."""

        self.cooldown = cooldown
        self.last_shot_time = 0.0

    def can_shoot(self, current_time: float) -> bool:
        """Verifica si ha pasado el tiempo suficiente desde el último disparo."""
        return (current_time - self.last_shot_time) >= self.cooldown


    @abstractmethod
    def __call__(self, x: float, y: float, current_time: float, *args: Any, **kwds: Any) -> Any:
        """Invoca el disparo como si fuera una función. Devuelve una bala (o lista de balas) si puede disparar, 
        o None si está en cooldown"""
        pass


class NoShot(ShotType):
    def __init__(self):
        super().__init__(cooldown=float('inf'))

    def __call__(self, *args: Any, **kwds: Any) -> None:
        return super().__call__(*args, **kwds)


class BasicShot(ShotType):
    def __init__(self, bullet_sprite: pygame.Surface, bullet_move_type: MoveType, cooldown: float = 1.0):
        super().__init__(cooldown)
        self.bullet_sprite = bullet_sprite
        self.bullet_move_type = bullet_move_type

    def __call__(self, x: float, y: float, current_time: float, context: Any, *args: Any, **kwds: Any) -> Any:
        if self.can_shoot(current_time):
            self.last_shot_time = current_time

            """Se devuelve la bala que será añadida al juego"""
            return Bullet(context, x, y, self.bullet_sprite, self.bullet_move_type)
        return None