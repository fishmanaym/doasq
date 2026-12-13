from abc import ABC, abstractmethod

import pygame

from core.game_context import GameContext
from entities.bullet import Bullet

from .move_types import MoveType


class ShotType(ABC):

    @abstractmethod
    def __call__(self, x: float, y: float, context: GameContext) -> list[Bullet]:
        pass


class NoShot(ShotType):

    def __call__(self, x: float, y: float, context: GameContext) -> list[Bullet]:
        return []


class BasicShot(ShotType):
    def __init__(self, bullet_sprite: pygame.Surface, bullet_move_type: MoveType) -> None:
        self.bullet_sprite = bullet_sprite
        self.bullet_move_type = bullet_move_type

    def __call__(self, x: float, y: float, context: GameContext) -> list[Bullet]:
        return [Bullet(context, x, y, self.bullet_sprite, self.bullet_move_type)]
