import pygame

from .assets import AssetManager, AudioId


class AudioManager:
    def __init__(self, asset_manager: AssetManager) -> None:
        self._asset_manager = asset_manager
        self.music_volume: float = 0.5
        self.sfx_volume: float = 0.7
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._dedicated_channels: dict[str, pygame.mixer.Channel] = {}

        if pygame.mixer.get_init() is None:
            try:
                pygame.mixer.init()
            except pygame.error:
                pass

        self._enabled = pygame.mixer.get_init() is not None
        if not self._enabled:
            return

        pygame.mixer.set_reserved(1)
        self._dedicated_channels["shoot"] = pygame.mixer.Channel(0)

        try:
            pygame.mixer.music.load(asset_manager.get_audio_path(AudioId.MUSIC))
            pygame.mixer.music.set_volume(self.music_volume)
        except (pygame.error, OSError):
            pass

        self._load_optional_sfx()

    def _load_optional_sfx(self) -> None:
        # Carga efectos si existen en AudioId; si alguno no existe aún, se ignora sin fallar
        sfx_map = {
            "shoot": getattr(AudioId, "SHOOT", None),
            "enemy_hit": getattr(AudioId, "ENEMY_HIT", None),
            "enemy_death": getattr(AudioId, "ENEMY_DEATH", None),
            "player_hurt": getattr(AudioId, "PLAYER_HURT", None),
            "button_click": getattr(AudioId, "BUTTON_CLICK", None),
            "pause": getattr(AudioId, "PAUSE", None),
            "victory": getattr(AudioId, "VICTORY", None),
            "defeat": getattr(AudioId, "DEFEAT", None),
        }
        for key, audio_id in sfx_map.items():
            if audio_id is None:
                continue
            try:
                path = self._asset_manager.get_audio_path(audio_id)
                sound = pygame.mixer.Sound(path)
            except (pygame.error, OSError):
                continue
            sound.set_volume(self.sfx_volume)
            self._sounds[key] = sound

    def start_music(self) -> None:
        if not self._enabled:
            return
        try:
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(loops=-1)
        except pygame.error:
            pass

    def set_music_volume(self, volume: float) -> None:
        self.music_volume = max(0.0, min(1.0, round(volume, 2)))
        if self._enabled:
            pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, volume: float) -> None:
        self.sfx_volume = max(0.0, min(1.0, round(volume, 2)))
        for sound in self._sounds.values():
            sound.set_volume(self.sfx_volume)

    def play_sfx(self, name: str) -> None:
        if not self._enabled:
            return
        sound = self._sounds.get(name)
        if sound is None:
            return
        sound.set_volume(self.sfx_volume)
        channel = self._dedicated_channels.get(name)
        if channel is not None:
            channel.play(sound)
        else:
            sound.play()
