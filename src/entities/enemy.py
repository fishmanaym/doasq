import pygame

from behaviors.move_types import MoveType
from behaviors.shot_types import ShotType
from core.game_context import GameContext
from entities.entity import Entity


class Enemy(Entity):
    def __init__(
        self,
        context: GameContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        hp: int,
        move_type: MoveType,
        shot_type: ShotType,
    ) -> None:
        super().__init__(context, x, y, sprite)
        self.hp = hp
        self.__move = move_type
        self.__shoot = shot_type

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def act(self) -> None:
        self.x, self.y = self.__move((self.x, self.y), self.context.dt)
        self.__shoot()
