from math import sqrt

import pygame

from behaviors.shot_types import ShotType

from .bullet import Bullet
from .entity import Entity
from .protocols import EntityContext


class Player(Entity):
    SQRT_2 = sqrt(2)

    def __init__(
        self,
        context: EntityContext,
        x: float,
        y: float,
        sprite: pygame.Surface,
        shot_type: ShotType,
        lives: int = 3,
        movement_speed: float = 400.0,
        hitbox_size: int = 8
    ) -> None:
        super().__init__(context, x, y, sprite)
        self.lives = lives
        self.movement_speed = movement_speed
        self.focused = False
        self.shooting = False
        self._shoot = shot_type
        self.invulnerable_timer = 0.0
        self.invulnerable_duration = 1.0
        self.hitbox_size = hitbox_size

    def move(self, direction: tuple[int, int]) -> None:
        movement = self.movement_speed * self.context.dt
        if self.focused:
            movement /= 2
        if direction[0] * direction[1] != 0:
            movement /= self.SQRT_2
        self._move_horizontal(movement * direction[0])
        self._move_vertical(movement * direction[1])

    def act(self) -> list[Bullet]:
        if not self.shooting:
            return []

        top_y = self.y - self.sprite.get_height() / 2
        bullet_specs = self._shoot(self.x, top_y, self.context.elapsed_time)
        return [Bullet(self.context, *spec) for spec in bullet_specs]

    def _move_horizontal(self, movement: float) -> None:
        half_width = self.sprite.get_width() / 2
        min_x = half_width
        max_x = self.context.screen.get_width() - half_width
        self.x = min(max(min_x, self.x + movement), max_x)

    def _move_vertical(self, movement: float) -> None:
        half_height = self.sprite.get_height() / 2
        min_y = half_height
        max_y = self.context.screen.get_height() - half_height
        self.y = min(max(min_y, self.y + movement), max_y)

    def get_rect(self) -> pygame.Rect:
        """Hitbox centrada en el cuerpo del lápiz."""
        offset_y = round(self.sprite.get_height() * 0.05)
        rect = pygame.Rect(0, 0, self.hitbox_size, self.hitbox_size)
        rect.center = (round(self.x), round(self.y) + offset_y)
        return rect

    def update(self) -> None:
        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - self.context.dt)

    def take_damage(self, amount: int = 1) -> None:
        if self.invulnerable_timer > 0:
            return
        self.lives = self.lives - amount
        self.invulnerable_timer = self.invulnerable_duration

    def draw(self) -> None:
        if self.invulnerable_timer <= 0 or int(self.invulnerable_timer / 0.08) % 2 == 0:
            super().draw()
        if self.focused:
            center = self.get_rect().center
            pygame.draw.circle(self.context.screen, (220, 40, 55), center, 5)
            pygame.draw.circle(self.context.screen, (255, 255, 255), center, 2)

    @property
    def is_alive(self) -> bool:
        return self.lives >= 0
