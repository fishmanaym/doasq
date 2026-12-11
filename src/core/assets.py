from pathlib import Path

import pygame


def load_sprite(path: str | Path, size: tuple[int, int] | None = None) -> pygame.Surface:
    """Carga un sprite con canal alfa y lo escala si se indica tamaño."""
    image = pygame.image.load(str(path)).convert_alpha()
    if size is not None:
        image = pygame.transform.smoothscale(image, size)
    return image
