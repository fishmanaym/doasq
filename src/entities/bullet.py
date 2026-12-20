import pygame

from behaviors.move_types import MoveType

from .entity import Entity
from .protocols import EntityContext


class Bullet(Entity):
    def __init__(
        self,
        context: EntityContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        move_type: MoveType,
        from_player: bool = False,
    ) -> None:
        super().__init__(context, x, y, sprite)
        self._move = move_type
        self.from_player = from_player
        self._alive = True

    def kill(self) -> None:
        """Marca la bala como muerta."""
        self._alive = False

    def update(self) -> None:
        """La bala se mueve usando su MoveType y el delta time del contexto."""
        self.x, self.y = self._move((self.x, self.y), self.context.dt)

    @property
    def is_alive(self) -> bool:
        return self._alive and self.in_bounds
