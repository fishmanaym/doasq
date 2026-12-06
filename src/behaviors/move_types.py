import math
from abc import ABC, abstractmethod
from collections.abc import Sequence


class MoveType(ABC):

    @abstractmethod
    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        pass


class StraightMove(MoveType):
    """Movimiento en línea recta dado un ángulo (en radianes) y una velocidad."""

    def __init__(self, angle: float, speed: float, *, degrees: bool = False) -> None:
        self.angle = math.radians(angle) if degrees else angle
        self.speed = speed

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        cx, cy = current_pos
        dx = math.cos(self.angle) * self.speed * dt
        dy = math.sin(self.angle) * self.speed * dt
        return cx + dx, cy + dy


class MoveToTarget(MoveType):
    """Movimiento en línea recta hasta llegar a una posición objetivo con una velocidad."""

    def __init__(self, target: tuple[float, float], speed: float) -> None:
        self.target = target
        self.speed = speed

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        tx, ty = self.target
        cx, cy = current_pos
        diff_x = tx - cx
        diff_y = ty - cy
        distance = math.hypot(diff_x, diff_y)

        step = self.speed * dt
        if step >= distance:
            return self.target

        scale = step / distance
        return cx + diff_x*scale, cy + diff_y*scale


class SinusoidalMove(MoveType):
    """Movimiento en línea recta según un ángulo y velocidad, oscilando en forma de onda."""

    def __init__(
        self,
        angle: float,
        speed: float,
        amplitude: float,
        frequency: float,
        *,
        phase: float = 0.0,
        degrees: bool = False,
    ) -> None:
        self.angle = math.radians(angle) if degrees else angle
        self.speed = speed
        self.amplitude = amplitude
        self.frequency = frequency
        self.phase = phase
        self._elapsed = 0.0

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        prev_wave = self.amplitude * math.sin(2.0 * math.pi * self.frequency * self._elapsed + self.phase)
        self._elapsed += dt
        curr_wave = self.amplitude * math.sin(2.0 * math.pi * self.frequency * self._elapsed + self.phase)
        wave_delta = curr_wave - prev_wave

        forward_dx = math.cos(self.angle) * self.speed * dt
        forward_dy = math.sin(self.angle) * self.speed * dt

        perp_angle = self.angle + math.pi / 2.0
        wave_dx = math.cos(perp_angle) * wave_delta
        wave_dy = math.sin(perp_angle) * wave_delta

        cx, cy = current_pos
        return cx + forward_dx + wave_dx, cy + forward_dy + wave_dy


class WaitMove(MoveType):
    """Mantiene la entidad quieta en su posición actual."""

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        return current_pos


class MoveSequence(MoveType):
    """Ejecuta una secuencia de movimientos, cada uno durante un tiempo determinado."""

    def __init__(self, steps: Sequence[tuple[MoveType, float]], *, loop: bool = False) -> None:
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
