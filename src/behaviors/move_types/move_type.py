from abc import ABC, abstractmethod
from collections.abc import Iterable


class MoveType(ABC):

    @abstractmethod
    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        pass

class NoMove(MoveType):
    """Mantiene la entidad quieta en su posición actual."""

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        return current_pos


class MoveSequence(MoveType):
    """Ejecuta una secuencia de movimientos, cada uno durante un tiempo determinado."""

    def __init__(self, steps: Iterable[tuple[MoveType, float]], *, loop: bool = False) -> None:
        self.steps = list(steps)
        self.loop = loop
        self._index = 0
        self._elapsed = 0.0

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        if not self.steps or self._index >= len(self.steps):
            return current_pos

        move_type, duration = self.steps[self._index]
        new_pos = move_type(current_pos, dt)

        self._elapsed += dt
        if self._elapsed >= duration:
            self._elapsed = 0.0
            self._index += 1
            if self._index >= len(self.steps) and self.loop:
                self._index = 0

        return new_pos


class CombinedMove(MoveType):
    """Combina varios movimientos sumando sus desplazamientos en cada frame."""

    def __init__(self, *moves: MoveType) -> None:
        self.moves = moves

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        x, y = current_pos
        for move in self.moves:
            nx, ny = move(current_pos, dt)
            x += nx - current_pos[0]
            y += ny - current_pos[1]
        return x, y
