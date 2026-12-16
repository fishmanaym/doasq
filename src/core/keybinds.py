from dataclasses import dataclass

import pygame


BINDABLE_ACTIONS = (
    "up_key",
    "down_key",
    "left_key",
    "right_key",
    "focus_key",
    "shot_key",
)

ACTION_LABELS = {
    "up_key": "Arriba",
    "down_key": "Abajo",
    "left_key": "Izquierda",
    "right_key": "Derecha",
    "focus_key": "Focus",
    "shot_key": "Disparar",
}


@dataclass
class Keybinds:
    up_key: int = pygame.K_w
    down_key: int = pygame.K_s
    left_key: int = pygame.K_a
    right_key: int = pygame.K_d
    focus_key: int = pygame.K_LSHIFT
    shot_key: int = pygame.K_SPACE

    def rebind(self, action: str, new_key: int, swap_if_used: bool = True) -> bool:
        if action not in BINDABLE_ACTIONS:
            return False

        current_key = getattr(self, action)
        if current_key == new_key:
            return True

        if swap_if_used:
            for other_action in BINDABLE_ACTIONS:
                if other_action != action and getattr(self, other_action) == new_key:
                    setattr(self, other_action, current_key)
                    break

        setattr(self, action, new_key)
        return True

    def reset_defaults(self) -> None:
        defaults = Keybinds()
        for action in BINDABLE_ACTIONS:
            setattr(self, action, getattr(defaults, action))