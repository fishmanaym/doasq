from dataclasses import dataclass

import pygame


@dataclass
class Keybinds:
    up_key: int = pygame.K_w
    down_key: int = pygame.K_s
    left_key: int = pygame.K_a
    right_key: int = pygame.K_d
    focus_key: int = pygame.K_LSHIFT
    shot_key: int = pygame.K_SPACE
