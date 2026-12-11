import pygame

from core.game_context import GameContext


class Entity:
    def __init__(self, context: GameContext, x: float, y: float, sprite: pygame.Surface) -> None:
        self.x = x
        self.y = y
        self.sprite = sprite
        self.context = context

    def draw(self):
        rect = self.sprite.get_rect(center=(round(self.x), round(self.y)))
        self.context.screen.blit(self.sprite, rect)
