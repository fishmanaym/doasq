from dataclasses import dataclass

import pygame

from behaviors.move_types import MoveType
from behaviors.shot_types import ShotType

from .enemy import Enemy
from .protocols import EntityContext


@dataclass
class BossPhase:
    sprite: pygame.Surface
    hp: int
    shot_type: ShotType


class Boss(Enemy):
    def __init__(
        self, context: EntityContext, x: float, y: float, move_type: MoveType, *phases: BossPhase
    ) -> None:
        if not phases:
            raise ValueError("Boss requires at least one BossPhase")
        initial = phases[0]
        super().__init__(
            context,
            x,
            y,
            sprite=initial.sprite,
            hp=initial.hp,
            move_type=move_type,
            shot_type=initial.shot_type,
        )
        self._phases = phases
        self._current_phase = 0

    @property
    def is_completed(self) -> bool:
        return (self._current_phase >= len(self._phases) - 1) and self.hp <= 0

    def take_damage(self, amount: int = 1) -> None:
        super().take_damage(amount)
        if self.hp <= 0 and self._current_phase + 1 < len(self._phases):
            self._set_phase(self._current_phase + 1)

    def _set_phase(self, phase: int) -> None:
        self._current_phase = phase
        phase_data = self._phases[phase]
        self.sprite = phase_data.sprite
        self.hp = phase_data.hp
        self._shoot = phase_data.shot_type
