from math import pi

import pygame

from behaviors.move_types import (
    AcceleratingMove,
    CombinedMove,
    CurvingMove,
    MoveSequence,
    NoMove,
    SinusoidalMove,
    StraightMove,
    StraightMoveToTarget,
)
from behaviors.shot_types import (
    AlternatingShot,
    CombinedShot,
    RadialShot,
    ShotType,
    SpiralShot,
    SpreadShot,
    StraightShot,
)
from entities import Enemy
from entities.boss import Boss, BossPhase

from .assets import AssetManager, PhasedSpriteId, SpriteId
from .game_context import GameContext
from .spawn_scheduler import SpawnScheduler, v_pattern_positions


def _build_boss_phases(
    boss_sprites: list[pygame.Surface],
    asset_manager: AssetManager,
) -> list[BossPhase]:
    """Crea las fases del jefe acumulando un ataque nuevo (números 1-9) en cada fase."""
    number_colors: list[tuple[int, int, int]] = [
        (20, 20, 25),     # 1: negro tinta
        (195, 30, 45),    # 2: rojo carmesí
        (20, 90, 200),    # 3: azul cobalto
        (20, 130, 65),    # 4: verde bosque
        (140, 35, 175),   # 5: morado intenso
        (205, 95, 10),    # 6: naranja quemado
        (0, 125, 145),    # 7: azul petróleo
        (175, 25, 110),   # 8: magenta oscuro
        (125, 85, 15),    # 9: ocre oscuro
    ]
    num_sprites = [
        asset_manager.get_text_sprite(str(n), size=(16, 16), color=color)
        for n, color in enumerate(number_colors, start=1)
    ]

    boss_attacks: list[ShotType] = [
        # 1: Anillo radial base
        RadialShot(
            bullet_sprite=num_sprites[0],
            speed=140.0,
            count=8,
            cooldown=2.2,
            offset=0.0,
            degrees=True,
        ),
        # 2: Espiral horaria de 2 brazos
        SpiralShot(
            bullet_sprite=num_sprites[1],
            speed=165.0,
            count=2,
            angle_step=22.0,
            cooldown=0.32,
            degrees=True,
        ),
        # 3: Abanico frontal alternado
        AlternatingShot(
            [
                SpreadShot(
                    num_sprites[2], speed=210.0, count=3, spread=54.0, base_angle=90.0, degrees=True
                ),
                SpreadShot(
                    num_sprites[2], speed=210.0, count=4, spread=72.0, base_angle=90.0, degrees=True
                ),
            ],
            cooldown=1.5,
        ),
        # 4: Espiral antihoraria de 2 brazos
        SpiralShot(
            bullet_sprite=num_sprites[3],
            speed=155.0,
            count=2,
            angle_step=-19.0,
            cooldown=0.38,
            degrees=True,
        ),
        # 5: Anillo radial lento desfasado
        RadialShot(
            bullet_sprite=num_sprites[4],
            speed=125.0,
            count=8,
            cooldown=2.6,
            offset=22.5,
            degrees=True,
        ),
        # 6: Abanico ancho divisor
        SpreadShot(
            bullet_sprite=num_sprites[5],
            speed=195.0,
            count=5,
            spread=120.0,
            base_angle=90.0,
            cooldown=2.0,
            degrees=True,
        ),
        # 7: Espiral curva horaria
        SpiralShot(
            bullet_sprite=num_sprites[6],
            speed=150.0,
            count=3,
            angle_step=25.0,
            bullet_angular_speed=18.0,
            cooldown=0.45,
            degrees=True,
        ),
        # 8: Ráfaga rápida estrecha hacia abajo
        SpreadShot(
            bullet_sprite=num_sprites[7],
            speed=255.0,
            count=3,
            spread=28.0,
            base_angle=90.0,
            cooldown=1.7,
            degrees=True,
        ),
        # 9: Espiral curva antihoraria
        SpiralShot(
            bullet_sprite=num_sprites[8],
            speed=145.0,
            count=3,
            angle_step=-25.0,
            bullet_angular_speed=-18.0,
            cooldown=0.48,
            degrees=True,
        ),
    ]

    # Con 8 sprites de jefe, la fase final añade los ataques 8 y 9 a la vez
    phase_attack_counts = [1, 2, 3, 4, 5, 6, 7, 9]

    return [
        BossPhase(
            sprite=sprite,
            hp=10 + i * 10,
            shot_type=CombinedShot(
                *boss_attacks[: phase_attack_counts[min(i, len(phase_attack_counts) - 1)]]
            ),
        )
        for i, sprite in enumerate(boss_sprites)
    ]


def load_enemies(
    spawn_scheduler: SpawnScheduler,
    context: GameContext,
    playfield: pygame.Surface,
    asset_manager: AssetManager,
) -> None:
    w = playfield.get_width()
    h = playfield.get_height()

    # Sprites de enemigos, jefe y balas de alto contraste sobre el fondo blanco
    enemy_sprite = asset_manager.get_sprite(SpriteId.ENEMY, size=(75, 42))
    boss_sprites = asset_manager.get_sprites(PhasedSpriteId.SUDOKU, size=(174, 174))

    bullet_black = asset_manager.get_text_sprite("2", size=(15, 15), color=(20, 20, 25))
    bullet_orange = asset_manager.get_text_sprite("4", size=(15, 15), color=(205, 95, 10))
    bullet_blue = asset_manager.get_text_sprite("6", size=(16, 16), color=(20, 90, 200))
    bullet_red = asset_manager.get_text_sprite("8", size=(16, 16), color=(195, 30, 45))
    bullet_green = asset_manager.get_text_sprite("0", size=(16, 16), color=(20, 130, 65))

    # --- Oleada 1 (1.5s): Exploradores en formación V bajando recto ---
    v_positions = v_pattern_positions(
        center_x=w * 0.5,
        vertex_y=-30.0,
        count=5,
        spacing_x=w * 0.14,
        spacing_y=h * 0.06,
        point_down=True,
    )
    spawn_scheduler.add_wave(
        spawn_time=1.5,
        factories=[
            lambda x=x, y=y: Enemy(
                context,
                x=x,
                y=y,
                sprite=enemy_sprite,
                hp=6,
                move_type=StraightMove(90.0, 95.0, degrees=True),
                shot_type=StraightShot(
                    bullet_sprite=bullet_black,
                    angle=90.0,
                    speed=220.0,
                    cooldown=1.4,
                    degrees=True,
                ),
            )
            for x, y in v_positions
        ],
    )

    # --- Oleada 2 (6.5s): Tejedores sinusoidales cruzados con abanico ---
    for i, (start_x, phase) in enumerate([(w * 0.25, 0.0), (w * 0.75, pi)]):
        spawn_scheduler.add_spawn(
            spawn_time=6.5 + i * 0.4,
            factory=lambda sx=start_x, ph=phase: Enemy(
                context,
                x=sx,
                y=-30.0,
                sprite=enemy_sprite,
                hp=10,
                move_type=SinusoidalMove(
                    90.0, 110.0, amplitude=70.0, frequency=0.65, phase=ph, degrees=True
                ),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_orange,
                    speed=230.0,
                    count=3,
                    spread=45.0,
                    base_angle=90.0,
                    cooldown=1.25,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 3 (12.0s): Torretas que entran, se detienen y alternan abanicos ---
    for col_x in (w * 0.22, w * 0.5, w * 0.78):
        spawn_scheduler.add_spawn(
            spawn_time=12.0,
            factory=lambda cx=col_x: Enemy(
                context,
                x=cx,
                y=-30.0,
                sprite=enemy_sprite,
                hp=16,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((cx, h * 0.22), 220.0), 1.5),
                        (NoMove(), 5.5),
                        (StraightMove(90.0, 180.0, degrees=True), 5.0),
                    ]
                ),
                shot_type=AlternatingShot(
                    [
                        SpreadShot(
                            bullet_orange, speed=210.0, count=5, spread=70.0, base_angle=90.0, degrees=True
                        ),
                        SpreadShot(
                            bullet_orange, speed=210.0, count=4, spread=52.0, base_angle=90.0, degrees=True
                        ),
                    ],
                    cooldown=0.95,
                ),
            ),
        )

    # --- Oleada 4 (20.0s): Escuadrones laterales en trayectoria curva con disparo radial ---
    for idx in range(3):
        spawn_scheduler.add_spawn(
            spawn_time=20.0 + idx * 0.65,
            factory=lambda: Enemy(
                context,
                x=-35.0,
                y=h * 0.22,
                sprite=enemy_sprite,
                hp=8,
                move_type=CurvingMove(0.0, 185.0, 22.0, degrees=True),
                shot_type=RadialShot(
                    bullet_sprite=bullet_blue,
                    speed=150.0,
                    count=8,
                    cooldown=1.7,
                    offset=0.0,
                    degrees=True,
                ),
            ),
        )
        spawn_scheduler.add_spawn(
            spawn_time=21.0 + idx * 0.65,
            factory=lambda: Enemy(
                context,
                x=w + 35.0,
                y=h * 0.22,
                sprite=enemy_sprite,
                hp=8,
                move_type=CurvingMove(180.0, 185.0, -22.0, degrees=True),
                shot_type=RadialShot(
                    bullet_sprite=bullet_blue,
                    speed=150.0,
                    count=8,
                    cooldown=1.7,
                    offset=22.5,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 5 (27.5s): Escolta en ∧ invertida con líder radial y flancos de abanico ---
    inv_v_positions = v_pattern_positions(
        center_x=w * 0.5,
        vertex_y=-40.0,
        count=5,
        spacing_x=w * 0.14,
        spacing_y=h * 0.08,
        point_down=False,
    )
    spawn_scheduler.add_wave(
        spawn_time=27.5,
        factories=[
            lambda idx=i, x=x, y=y: Enemy(
                context,
                x=x,
                y=y,
                sprite=enemy_sprite,
                hp=20 if idx == 2 else 12,
                move_type=MoveSequence(
                    [
                        (StraightMove(90.0, 140.0, degrees=True), 1.6),
                        (NoMove(), 4.5),
                        (StraightMove(90.0, 160.0, degrees=True), 5.0),
                    ]
                ),
                shot_type=(
                    RadialShot(
                        bullet_red, speed=160.0, count=10, cooldown=1.5, offset=0.0, degrees=True
                    )
                    if idx == 2
                    else SpreadShot(
                        bullet_black,
                        speed=230.0,
                        count=3,
                        spread=36.0,
                        base_angle=90.0,
                        cooldown=1.25,
                        degrees=True,
                    )
                ),
            )
            for i, (x, y) in enumerate(inv_v_positions)
        ],
    )

    # --- Oleada 6 (35.5s): Gemelos en espiral (mini-jefes previos al jefe) ---
    for pos_x, spin_step, b_sprite in [
        (w * 0.28, 18.0, bullet_red),
        (w * 0.72, -18.0, bullet_blue),
    ]:
        spawn_scheduler.add_spawn(
            spawn_time=35.5,
            factory=lambda px=pos_x, step=spin_step, spr=b_sprite: Enemy(
                context,
                x=px,
                y=-40.0,
                sprite=enemy_sprite,
                hp=32,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((px, h * 0.24), 190.0), 1.6),
                        (SinusoidalMove(90.0, 0.0, 40.0, 0.35, degrees=True), 8.5),
                        (StraightMove(90.0, 170.0, degrees=True), 5.0),
                    ]
                ),
                shot_type=SpiralShot(
                    bullet_sprite=spr,
                    speed=170.0,
                    count=4,
                    angle_step=step,
                    cooldown=0.28,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 7 (47.0s): Carga rápida final antes del jefe ---
    for idx in range(6):
        from_left = idx % 2 == 0
        start_x = -30.0 if from_left else w + 30.0
        move_angle = 22.0 if from_left else 158.0
        spawn_scheduler.add_spawn(
            spawn_time=47.0 + idx * 0.55,
            factory=lambda sx=start_x, ang=move_angle: Enemy(
                context,
                x=sx,
                y=h * 0.14,
                sprite=enemy_sprite,
                hp=6,
                move_type=AcceleratingMove(ang, initial_speed=150.0, acceleration=110.0, max_speed=360.0, degrees=True),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_green,
                    speed=240.0,
                    count=3,
                    spread=30.0,
                    base_angle=90.0,
                    cooldown=1.1,
                    degrees=True,
                ),
            ),
        )

    # --- Jefe Final (55.0s): Sudoku ---
    boss_phases = _build_boss_phases(boss_sprites, asset_manager)
    spawn_scheduler.add_spawn(
        spawn_time=55.0,
        factory=lambda: Boss(
            context,
            w * 0.5,
            -90.0,
            MoveSequence(
                [
                    (StraightMoveToTarget((w * 0.5, h * 0.20), 140.0), 2.3),
                    (
                        CombinedMove(
                            SinusoidalMove(90.0, 0.0, 150.0, 0.12, degrees=True),
                            SinusoidalMove(0.0, 0.0, 30.0, 0.24),
                        ),
                        99999.0,
                    ),
                ]
            ),
            *boss_phases,
        ),
    )
