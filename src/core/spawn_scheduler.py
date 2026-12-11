import bisect
from collections.abc import Callable
from dataclasses import dataclass

from core.entity_manager import EntityManager
from entities.enemy import Enemy

SpawnResult = Enemy | list[Enemy]


@dataclass
class ScheduledSpawn:
    spawn_time: float
    factory: Callable[[], SpawnResult]


class SpawnScheduler:
    def __init__(self, entity_manager: EntityManager) -> None:
        self.entity_manager = entity_manager
        self.spawns: list[ScheduledSpawn] = []

    def add_spawn(self, spawn_time: float, factory: Callable[[], SpawnResult]) -> None:
        # Keep descending by spawn_time so check_spawn can pop() in O(1).
        # It's sorted in reverse because pop() is O(1) but pop(0) is O(N).
        bisect.insort(
            self.spawns,
            ScheduledSpawn(spawn_time=spawn_time, factory=factory),
            key=lambda s: -s.spawn_time,
        )

    def add_wave(self, spawn_time: float, factories: list[Callable[[], Enemy]]) -> None:
        self.add_spawn(spawn_time, lambda: [make_enemy() for make_enemy in factories])

    def check_spawn(self, current_time: float) -> None:
        while self.spawns and current_time >= self.spawns[-1].spawn_time:
            created = self.spawns.pop().factory()
            if isinstance(created, list):
                self.entity_manager.add_enemies(created)
            else:
                self.entity_manager.add_enemy(created)


def v_pattern_positions(
    center_x: float,
    vertex_y: float,
    count: int,
    spacing_x: float = 55.0,
    spacing_y: float = 35.0,
    point_down: bool = True,
) -> list[tuple[float, float]]:
    """Genera posiciones (x, y) formando una V centrada en center_x."""
    if count <= 0:
        return []

    mid = (count - 1) / 2.0
    y_dir = -1.0 if point_down else 1.0

    positions: list[tuple[float, float]] = []
    for i in range(count):
        offset = i - mid
        x = center_x + offset * spacing_x
        y = vertex_y + abs(offset) * spacing_y * y_dir
        positions.append((x, y))

    return positions
