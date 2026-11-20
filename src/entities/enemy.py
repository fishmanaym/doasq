from collections.abc import Callable, Iterable
from typing import Any
import pygame
from entities.entity import Entity
from game_context import GameContext
from dataclasses import dataclass, field


@dataclass(frozen=True)
class EnemyAction:
    type: Callable[..., Any]
    args: Iterable[Any] = ()
    kwargs: dict[str, Any] = field(default_factory=dict)


class Enemy(Entity):
    def __init__(self, context: GameContext, x: float, y: float, sprite: pygame.Surface, hp: int, actions: list[EnemyAction]) -> None:
        super().__init__(context, x, y, sprite)
        self.hp = hp
        self.actions = actions


    def act(self):
        if (self.actions):
            action = self.actions.pop(0)
            action.type(self, *action.args, **action.kwargs)
        else:
            pass
            # hacer que desaparezca de alguna forma supongo


    def move(self, x, y, *, speed=None, acceleration=0.0, max_speed=float("inf"), max_acceleration=float("inf"), acceleration_decay=0.0):
        if (not speed):
            self.x = x
            self.y = y
        # hacer que el movimiento sea progresivo similar a como se hace el


    def shoot(self):
        pass


    def wait(self, turns):
        # hacer algo para que el tiempo que tarda no sea dependiente de los frames
        if turns > 0:
            self.actions.insert(0, EnemyAction(Enemy.wait, (turns - 1,)))
