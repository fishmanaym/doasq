from typing import Protocol

import pygame


class EntityContext(Protocol):
    """Minimal runtime context required by entities."""

    screen: pygame.Surface
    dt: float
    elapsed_time: float


class AudioSink(Protocol):
    """Minimal sound-effect interface required by EntityManager."""

    def play_sfx(self, name: str) -> None: ...
