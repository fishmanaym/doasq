from collections.abc import Callable, Iterable
from typing import Any
import pygame
from entities.entity import Entity
from game_context import GameContext

from src.move_types import MoveType
from src.shot_types import ShotType


class Enemy(Entity):
    def __init__(self, context: GameContext, x: float, y: float, sprite: pygame.Surface, hp: int, move_type: MoveType, shot_type: ShotType) -> None:
        super().__init__(context, x, y, sprite)
        self.hp = hp
        self.__move = move_type
        self.__shoot = shot_type


    def act(self):
        self.__move()
        self.__shoot()
