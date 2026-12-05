from dataclasses import dataclass
from typing import Callable

from core.entity_manager import EntityManager
from entities.enemy import Enemy

SpawnResult = Enemy | list[Enemy]


@dataclass
class ScheduledSpawn:
    spawn_time: float
    factory: Callable[[], SpawnResult]
    spawned: bool = False


class SpawnScheduler:
    def __init__(self, entity_manager: EntityManager) -> None:
        self.entity_manager = entity_manager
        self.spawns: list[ScheduledSpawn] = []

    def add_spawn(self, spawn_time: float, factory: Callable[[], SpawnResult]) -> None:
        self.spawns.append(ScheduledSpawn(spawn_time=spawn_time, factory=factory))

    def add_wave(self, spawn_time: float, factories: list[Callable[[], Enemy]]) -> None:
        self.add_spawn(spawn_time, lambda: [make_enemy() for make_enemy in factories])

    def check_spawn(self, current_time: float) -> None:
        for item in self.spawns:
            if not item.spawned and current_time >= item.spawn_time:
                created = item.factory()
                if isinstance(created, list):
                    self.entity_manager.add_enemies(created)
                else:
                    self.entity_manager.add_enemy(created)
                item.spawned = True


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