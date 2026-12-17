import re
from enum import StrEnum
from pathlib import Path

import pygame


class SpriteId(StrEnum):
    PLAYER = "pencil.png"
    ENEMY = "eraser.png"
    LIFE = "pencil_sharpener.png"
    BACKGROUND = "background.png"


class PhasedSpriteId(StrEnum):
    SUDOKU = "sudoku"


class AudioId(StrEnum):
    MUSIC = "bgm.mp3"
    SHOOT = "shoot.mp3"
    ENEMY_HIT = "enemy_hit.mp3"
    ENEMY_DEATH = "enemy_death.mp3"
    PLAYER_HURT = "player_hurt.mp3"
    BUTTON_CLICK = "button_click.mp3"
    PAUSE = "pause.mp3"
    VICTORY = "victory.mp3"
    DEFEAT = "defeat.mp3"


class AssetManager:
    BASE_DIR = Path(__file__).resolve().parent.parent
    ASSETS_DIR = BASE_DIR / "assets"
    IMAGES_DIR = ASSETS_DIR / "images"
    AUDIOS_DIR = ASSETS_DIR / "audios"

    def __init__(self) -> None:
        self._sprites = {
            sprite_id: self._load_sprite(self.IMAGES_DIR / sprite_id)
            for sprite_id in SpriteId
        }
        self._phased_sprites = {
            sprite_id: [
                self._load_sprite(path)
                for path in sorted(
                    (self.IMAGES_DIR / sprite_id).glob("*.png"),
                    key=self._natural_sort_key,
                )
            ]
            for sprite_id in PhasedSpriteId
        }

    @staticmethod
    def _natural_sort_key(path: Path) -> tuple[int, str]:
        match = re.search(r"\d+", path.stem)
        return (int(match.group()) if match else 0, path.stem)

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

    def get_sprites(
        self, id: PhasedSpriteId, size: tuple[int, int] | None = None
    ) -> list[pygame.Surface]:
        sprites = self._phased_sprites[id]
        if size is not None:
            sprites = [pygame.transform.smoothscale(sprite, size) for sprite in sprites]
        return sprites

    def get_text_sprite(
        self,
        text: str,
        size: tuple[int, int] | None = None,
        color: tuple[int, int, int] = (0, 0, 0),
    ) -> pygame.Surface:
        font = pygame.font.Font(None, 32)
        sprite = font.render(text, True, color).convert_alpha()
        if size is not None:
            sprite = pygame.transform.smoothscale(sprite, size)
        return sprite

    def get_audio_path(self, id: AudioId) -> Path:
        return self.AUDIOS_DIR / id
