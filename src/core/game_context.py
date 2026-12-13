import pygame


class GameContext:
    def __init__(
        self,
        screen: pygame.Surface,
    ) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.dt = 0.1
        self.elapsed_time = 0.0

    def update_dt(self) -> None:
        self.dt = self.clock.tick(60) / 1000
        self.elapsed_time += self.dt
