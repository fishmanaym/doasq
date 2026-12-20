import pygame

from .protocols import EntityContext


class Entity:
    def __init__(self, context: EntityContext, x: float, y: float, sprite: pygame.Surface) -> None:
        self.x = x
        self.y = y
        self.sprite = sprite
        self.context = context

    def draw(self):
        rect = self.sprite.get_rect(center=(round(self.x), round(self.y)))
        self.context.screen.blit(self.sprite, rect)

    @property
    def in_bounds(self) -> bool:
        w, h = self.sprite.get_size()
        screen_w, screen_h = self.context.screen.get_size()

        return -w < self.x < screen_w + w and -h < self.y < screen_h + h

    def get_rect(self) -> pygame.Rect:
        return self.sprite.get_rect(center=(round(self.x), round(self.y)))