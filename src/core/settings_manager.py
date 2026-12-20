import json
from pathlib import Path
from typing import Any

import pygame

from .audio_manager import AudioManager
from .keybinds import BINDABLE_ACTIONS, Keybinds
from .renderer import Renderer


class SettingsManager:
    """Carga y guarda la configuración persistente del juego en disco."""

    def __init__(self, path: Path | None = None) -> None:
        if path is None:
            pref_dir = pygame.system.get_pref_path("", "doasq")
            path = Path(pref_dir) / "settings.json"
        self.path = path

    @staticmethod
    def defaults() -> dict[str, Any]:
        default_keys = Keybinds()
        return {
            "music_volume": 0.5,
            "sfx_volume": 0.7,
            "windowed_size": [Renderer.LOGICAL_WIDTH, Renderer.LOGICAL_HEIGHT],
            "fullscreen": False,
            "keybinds": {action: getattr(default_keys, action) for action in BINDABLE_ACTIONS},
        }

    @staticmethod
    def _is_int(value: Any) -> bool:
        return isinstance(value, int) and not isinstance(value, bool)

    @staticmethod
    def _is_number(value: Any) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def load(self) -> dict[str, Any]:
        defaults = self.defaults()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return defaults
        except (OSError, json.JSONDecodeError):
            return defaults

        result = defaults.copy()
        result["keybinds"] = defaults["keybinds"].copy()

        if self._is_number(data.get("music_volume")):
            result["music_volume"] = float(data["music_volume"])
        if self._is_number(data.get("sfx_volume")):
            result["sfx_volume"] = float(data["sfx_volume"])

        windowed_size = data.get("windowed_size")
        if (
            isinstance(windowed_size, (list, tuple))
            and len(windowed_size) == 2
            and self._is_int(windowed_size[0])
            and self._is_int(windowed_size[1])
            and windowed_size[0] > 0
            and windowed_size[1] > 0
        ):
            result["windowed_size"] = [windowed_size[0], windowed_size[1]]

        if isinstance(data.get("fullscreen"), bool):
            result["fullscreen"] = data["fullscreen"]

        saved_keybinds = data.get("keybinds")
        if isinstance(saved_keybinds, dict):
            for action in BINDABLE_ACTIONS:
                key_code = saved_keybinds.get(action)
                if self._is_int(key_code):
                    result["keybinds"][action] = key_code

        return result

    def save(
        self,
        keybinds: Keybinds,
        audio_manager: AudioManager,
        renderer: Renderer,
    ) -> None:
        payload = {
            "music_volume": audio_manager.music_volume,
            "sfx_volume": audio_manager.sfx_volume,
            "windowed_size": list(renderer.windowed_size),
            "fullscreen": renderer.fullscreen,
            "keybinds": {action: getattr(keybinds, action) for action in BINDABLE_ACTIONS},
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except OSError:
            pass
