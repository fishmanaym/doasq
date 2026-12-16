import pygame

from .assets import AssetManager, AudioId


class AudioManager:
    def __init__(self, asset_manager: AssetManager) -> None:
        pygame.mixer.music.load(asset_manager.get_audio_path(AudioId.MUSIC))

    def start_music(self) -> None:
        pygame.mixer.music.play(loops=-1)
