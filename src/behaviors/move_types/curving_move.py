import math

from .move_type import MoveType


class CurvingMove(MoveType):
    """Movimiento con velocidad constante cuya dirección rota progresivamente."""

    def __init__(
        self,
        angle: float,
        speed: float,
        angular_speed: float,
        *,
        degrees: bool = False,
    ) -> None:
        self.angle = math.radians(angle) if degrees else angle
        self.speed = speed
        self.angular_speed = math.radians(angular_speed) if degrees else angular_speed

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        cx, cy = current_pos
        dx = math.cos(self.angle) * self.speed * dt
        dy = math.sin(self.angle) * self.speed * dt
        self.angle += self.angular_speed * dt
        return cx + dx, cy + dy


class AcceleratingMove(MoveType):
    """Movimiento en línea recta cuya velocidad cambia con una aceleración constante."""

    def __init__(
        self,
        angle: float,
        initial_speed: float,
        acceleration: float,
        *,
        min_speed: float = 0.0,
        max_speed: float | None = None,
        degrees: bool = False,
    ) -> None:
        self.angle = math.radians(angle) if degrees else angle
        self.speed = initial_speed
        self.acceleration = acceleration
        self.min_speed = min_speed
        self.max_speed = max_speed

    def __call__(self, current_pos: tuple[float, float], dt: float) -> tuple[float, float]:
        cx, cy = current_pos
        dx = math.cos(self.angle) * self.speed * dt
        dy = math.sin(self.angle) * self.speed * dt

        self.speed += self.acceleration * dt
        self.speed = max(self.speed, self.min_speed)
        if self.max_speed is not None:
            self.speed = min(self.speed, self.max_speed)

        return cx + dx, cy + dy
