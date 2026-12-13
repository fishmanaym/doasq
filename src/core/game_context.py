import pygame


class GameContext:
    def __init__(
        self,
        screen: pygame.Surface,
        up_key: int = pygame.K_w,
        down_key: int = pygame.K_s,
        left_key: int = pygame.K_a,
        right_key: int = pygame.K_d,
        shot_key: int = pygame.K_SPACE,
    ) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.dt = 0.1
        self.elapsed_time = 0.0
        self.left_key = left_key
        self.right_key = right_key
        self.up_key = up_key
        self.down_key = down_key
        self.shot_key = shot_key

    def update_dt(self) -> None:
        self.dt = self.clock.tick(60) / 1000
        self.elapsed_time += self.dt