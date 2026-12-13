from enum import StrEnum
from pathlib import Path

import pygame


class SpriteId(StrEnum):
    PLAYER = "pencil.png"
    ENEMY = "eraser.png"
    BULLET = "shot.png"


class AssetManager:
    BASE_DIR = Path(__file__).resolve().parent.parent
    ASSETS_DIR = BASE_DIR / "assets"
    IMAGES_DIR = ASSETS_DIR / "images"

    def __init__(self) -> None:
        self._sprites = {
            sprite_id: self._load_sprite(self.IMAGES_DIR / sprite_id)
            for sprite_id in SpriteId
        }

    def _load_sprite(self, path: str | Path, alpha: bool = True) -> pygame.Surface:
        surface = pygame.image.load(path)
        if alpha:
            surface = surface.convert_alpha()
        return surface

    def get_sprite(self, id: SpriteId, size: tuple[int, int] | None = None) -> pygame.Surface:
        sprite = self._sprites[id]
        if size is not None:
            sprite = pygame.transform.smoothscale(sprite, size)
        return sprite
