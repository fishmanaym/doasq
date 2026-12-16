from math import pi

import pygame

from behaviors.move_types import (
    CombinedMove,
    SinusoidalMove,
    StraightMove,
    StraightMoveToTarget,
)
from behaviors.shot_types import RadialShot, SpreadShot, StraightShot
from entities import Enemy
from entities.boss import Boss, BossPhase

from .assets import AssetManager, PhasedSpriteId, SpriteId
from .game_context import GameContext
from .spawn_scheduler import SpawnScheduler, v_pattern_positions


def load_enemies(
    spawn_scheduler: SpawnScheduler,
    context: GameContext,
    playfield: pygame.Surface,
    asset_manager: AssetManager,
) -> None:
    # load sprites
    enemy_sprite = asset_manager.get_sprite(SpriteId.ENEMY, size=(75, 42))
    bullet_sprite = asset_manager.get_sprite(SpriteId.BULLET, size=(15, 15))
    boss_sprites = asset_manager.get_sprites(PhasedSpriteId.SUDOKU, size=(174, 174))

    # Sample single enemy spawn
    spawn_scheduler.add_spawn(
        spawn_time=5.0,
        factory=lambda: Enemy(
            context,
            x=playfield.get_width(),
            y=100.0,
            sprite=enemy_sprite,
            hp=10,
            move_type=SinusoidalMove(pi, 500, 70, 1.5),
            shot_type=SpreadShot(
                bullet_sprite=bullet_sprite,
                speed=220.0,
                count=5,
                spread=60.0,
                base_angle=90.0,
                cooldown=0.5,
                degrees=True,
            ),
        ),
    )

    # Sample enemy spawn wave in a V pattern (point_down=True)
    positions = v_pattern_positions(
        center_x=50,
        vertex_y=600.0,
        count=5,
        spacing_x=100.0,
        spacing_y=35.0,
        point_down=True,
    )
    spawn_scheduler.add_wave(
        spawn_time=7.0,
        factories=[
            lambda x=x, y=y: Enemy(
                context,
                x=x,
                y=y,
                sprite=enemy_sprite,
                hp=10,
                move_type=StraightMove(0, 100),
                shot_type=StraightShot(
                    bullet_sprite=bullet_sprite,
                    angle=pi / 2,
                    speed=100,
                    cooldown=1.0,
                    degrees=False,
                ),
            )
            for x, y in positions
        ],
    )

    # Sample enemy spawn wave in a ∧ pattern (point_down=False)
    positions = v_pattern_positions(
        center_x=playfield.get_width() / 2,
        vertex_y=200.0,
        count=5,
        spacing_x=150.0,
        spacing_y=100.0,
        point_down=False,
    )
    spawn_scheduler.add_wave(
        spawn_time=10.0,
        factories=[
            lambda x=x, y=y: Enemy(
                context,
                x=x,
                y=y,
                sprite=enemy_sprite,
                hp=10,
                move_type=StraightMoveToTarget((-50, 200), 1000),
                shot_type=RadialShot(
                    bullet_sprite=bullet_sprite,
                    speed=120.0,
                    count=12,
                    cooldown=3.0,
                    offset=0.0,
                    degrees=True,
                ),
            )
            for x, y in positions
        ],
    )

    # Sample boss spawn
    boss_phases = [
        BossPhase(
            sprite=sprite,
            hp=i + 1,
            shot_type=RadialShot(
                bullet_sprite=bullet_sprite,
                speed=140.0 + i * 15.0,
                count=8 + i * 2,
                cooldown=2.0,
                offset=0.0,
                degrees=True,
            ),
        )
        for i, sprite in enumerate(boss_sprites)
    ]
    spawn_scheduler.add_spawn(
        spawn_time=5.0,
        factory=lambda: Boss(
            context,
            playfield.get_width() / 2,
            120.0,
            CombinedMove(
                SinusoidalMove(90.0, 0.0, 180.0, 0.1, degrees=True),
                SinusoidalMove(0.0, 0.0, 40.0, 0.2),
            ),
            *boss_phases,
        ),
    )
