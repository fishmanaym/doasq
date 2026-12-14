import math

from .move_type import MoveType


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
