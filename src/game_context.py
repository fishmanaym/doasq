import pygame


class GameContext:
    def __init__(self, screen: pygame.Surface, up_key=pygame.K_w, down_key=pygame.K_s, left_key=pygame.K_a, right_key=pygame.K_d) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.dt = 0.1
        self.left_key = left_key
        self.right_key = right_key
        self.up_key = up_key
        self.down_key = down_key

    def update_dt(self):
        self.dt = self.clock.tick(60) / 1000
