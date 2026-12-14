import math

from .move_type import MoveType


class StraightMove(MoveType):
    """Movimiento en línea recta dado un ángulo (en radianes) y una velocidad."""

    def __init__(self, angle: float, speed: float, *, degrees: bool = False) -> None:
        self.angle = math.radians(angle) if degrees else angle
        self.speed = speed

    def __call__(
        self, current_pos: tuple[float, float], dt: float
    ) -> tuple[float, float]:
        cx, cy = current_pos
        dx = math.cos(self.angle) * self.speed * dt
        dy = math.sin(self.angle) * self.speed * dt
        return cx + dx, cy + dy


class StraightMoveToTarget(MoveType):
    """Movimiento en línea recta hasta llegar a una posición objetivo con una velocidad."""

    def __init__(self, target: tuple[float, float], speed: float) -> None:
        self.target = target
        self.speed = speed

    def __call__(
        self, current_pos: tuple[float, float], dt: float
    ) -> tuple[float, float]:
        tx, ty = self.target
        cx, cy = current_pos
        diff_x = tx - cx
        diff_y = ty - cy
        distance = math.hypot(diff_x, diff_y)

        step = self.speed * dt
        if step >= distance:
            return self.target

        scale = step / distance
        return cx + diff_x * scale, cy + diff_y * scale
