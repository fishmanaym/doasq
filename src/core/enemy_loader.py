from collections.abc import Callable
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
    AimedShot,
    AlternatingShot,
    CombinedShot,
    RadialShot,
    ShotType,
    SpiralShot,
    SpreadShot,
)
from entities import Boss, BossPhase, Enemy

from .assets import AssetManager, PhasedSpriteId, SpriteId
from .game_context import GameContext
from .spawn_scheduler import SpawnScheduler

NUMBER_COLORS: dict[int, tuple[int, int, int]] = {
    1: (20, 20, 25),     # negro tinta
    2: (205, 95, 10),    # naranja quemado
    3: (0, 125, 145),    # azul petróleo
    4: (20, 130, 65),    # verde bosque
    5: (140, 35, 175),   # morado intenso
    6: (195, 30, 45),    # rojo carmesí
    7: (20, 90, 200),    # azul cobalto
    8: (175, 25, 110),   # magenta oscuro
    9: (125, 85, 15),    # ocre oscuro
}


def _build_number_sprites(asset_manager: AssetManager) -> dict[int, pygame.Surface]:
    """Genera los sprites de balas numeradas (1-9) con un color fijo por número."""
    return {
        n: asset_manager.get_text_sprite(str(n), size=(16, 16), color=color)
        for n, color in NUMBER_COLORS.items()
    }


def _build_boss_phases(
    boss_sprites: list[pygame.Surface],
    num_sprites: dict[int, pygame.Surface],
    target_pos: Callable[[], tuple[float, float]],
) -> list[BossPhase]:
    """Crea las fases del jefe acumulando un ataque nuevo (números 1-9) en cada fase."""

    boss_attacks: list[ShotType] = [
        # 1: Anillo radial base
        RadialShot(
            bullet_sprite=num_sprites[1],
            speed=140.0,
            count=12,
            cooldown=1.6,
            offset=0.0,
            degrees=True,
        ),
        # 2: Espiral horaria de 2 brazos
        SpiralShot(
            bullet_sprite=num_sprites[2],
            speed=152.0,
            count=2,
            angle_step=22.0,
            cooldown=0.33,
            degrees=True,
        ),
        # 3: Abanico frontal alternado
        AlternatingShot(
            [
                SpreadShot(
                    num_sprites[3], speed=190.0, count=3, spread=54.0, base_angle=90.0, degrees=True
                ),
                SpreadShot(
                    num_sprites[3], speed=190.0, count=5, spread=80.0, base_angle=90.0, degrees=True
                ),
            ],
            cooldown=1.45,
        ),
        # 4: Espiral antihoraria de 2 brazos
        SpiralShot(
            bullet_sprite=num_sprites[4],
            speed=145.0,
            count=2,
            angle_step=-19.0,
            cooldown=0.40,
            degrees=True,
        ),
        # 5: Anillo radial lento desfasado
        RadialShot(
            bullet_sprite=num_sprites[5],
            speed=122.0,
            count=9,
            cooldown=2.35,
            offset=20.0,
            degrees=True,
        ),
        # 6: Abanico de 3 balas apuntado al jugador
        AimedShot(
            bullet_sprite=num_sprites[6],
            target_pos=target_pos,
            speed=185.0,
            count=3,
            spread=12.0,
            cooldown=1.0,
            degrees=True,
        ),
        # 7: Barreras alrededor del jugador
        AimedShot(
            bullet_sprite=num_sprites[7],
            target_pos=target_pos,
            speed=350.0,
            count=2,
            spread=45.0,
            cooldown=0.1,
            degrees=True,
        ),
        # 8: Ráfaga estrecha hacia abajo
        SpreadShot(
            bullet_sprite=num_sprites[8],
            speed=215.0,
            count=3,
            spread=28.0,
            base_angle=90.0,
            cooldown=1.75,
            degrees=True,
        ),
        # 9: Espiral curva antihoraria
        SpiralShot(
            bullet_sprite=num_sprites[9],
            speed=135.0,
            count=2,
            angle_step=-25.0,
            bullet_angular_speed=-15.0,
            cooldown=0.52,
            degrees=True,
        ),
    ]

    # Con 8 sprites de jefe, cada fase añade el siguiente número (y la fase 8 suma 8 y 9)
    phase_attack_counts = [1, 2, 3, 4, 5, 6, 7, 9]

    return [
        BossPhase(
            sprite=sprite,
            hp=25 + i * 12,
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
    target_pos: Callable[[], tuple[float, float]] | None = None,
) -> None:
    w = playfield.get_width()
    h = playfield.get_height()
    aim_target = target_pos or (lambda: (w * 0.5, h * 0.8))

    # Sprites de enemigos, jefe y balas de alto contraste sobre el fondo blanco
    enemy_sprite = asset_manager.get_sprite(SpriteId.ENEMY, size=(75, 42))
    boss_sprites = asset_manager.get_sprites(PhasedSpriteId.SUDOKU, size=(174, 174))

    num_sprites = _build_number_sprites(asset_manager)
    bullet_black = num_sprites[1]
    bullet_orange = num_sprites[2]
    bullet_green = num_sprites[4]
    bullet_red = num_sprites[6]
    bullet_blue = num_sprites[7]

    # --- Oleada 1 (1.2s): Torreta radial central + patrullas horizontales ---
    spawn_scheduler.add_spawn(
        spawn_time=1.2,
        factory=lambda: Enemy(
            context,
            x=w * 0.5,
            y=-30.0,
            sprite=enemy_sprite,
            hp=16,
            move_type=MoveSequence(
                [
                    (StraightMoveToTarget((w * 0.5, h * 0.18), 200.0), 1.2),
                    (NoMove(), 4.5),
                    (StraightMove(-90.0, 170.0, degrees=True), 4.0),
                ]
            ),
            shot_type=RadialShot(
                bullet_sprite=bullet_blue,
                speed=155.0,
                count=8,
                cooldown=1.25,
                offset=0.0,
                degrees=True,
            ),
        ),
    )
    for idx in range(4):
        from_left = idx % 2 == 0
        start_x = -35.0 if from_left else w + 35.0
        move_angle = 0.0 if from_left else 180.0
        y_pos = h * (0.14 if idx < 2 else 0.26)
        spawn_scheduler.add_spawn(
            spawn_time=1.6 + idx * 0.7,
            factory=lambda sx=start_x, yp=y_pos, ang=move_angle: Enemy(
                context,
                x=sx,
                y=yp,
                sprite=enemy_sprite,
                hp=7,
                move_type=StraightMove(ang, 185.0, degrees=True),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_black,
                    speed=195.0,
                    count=3,
                    spread=34.0,
                    base_angle=90.0,
                    cooldown=1.15,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 2 (6.5s): Dos torretas altas + cazas sinusoidales laterales ---
    for col_x, exit_ang in [(w * 0.30, 180.0), (w * 0.70, 0.0)]:
        spawn_scheduler.add_spawn(
            spawn_time=6.5,
            factory=lambda cx=col_x, ex=exit_ang: Enemy(
                context,
                x=cx,
                y=-30.0,
                sprite=enemy_sprite,
                hp=15,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((cx, h * 0.16), 210.0), 1.2),
                        (NoMove(), 4.8),
                        (StraightMove(ex, 190.0, degrees=True), 4.0),
                    ]
                ),
                shot_type=AlternatingShot(
                    [
                        SpreadShot(
                            bullet_orange, speed=205.0, count=2, spread=24.0, base_angle=90.0, degrees=True
                        ),
                        SpreadShot(
                            bullet_orange, speed=205.0, count=3, spread=44.0, base_angle=90.0, degrees=True
                        ),
                    ],
                    cooldown=0.95,
                ),
            ),
        )
    for idx in range(4):
        from_left = idx % 2 == 0
        start_x = -35.0 if from_left else w + 35.0
        move_angle = 0.0 if from_left else 180.0
        spawn_scheduler.add_spawn(
            spawn_time=7.0 + idx * 0.65,
            factory=lambda sx=start_x, ang=move_angle, ph=idx * 0.8: Enemy(
                context,
                x=sx,
                y=h * 0.28,
                sprite=enemy_sprite,
                hp=7,
                move_type=SinusoidalMove(
                    ang, 165.0, amplitude=35.0, frequency=0.8, phase=ph, degrees=True
                ),
                shot_type=AimedShot(
                    bullet_sprite=bullet_black,
                    target_pos=aim_target,
                    speed=210.0,
                    count=1,
                    cooldown=0.42,
                ),
            ),
        )

    # --- Oleada 3 (12.5s): Núcleo en espiral + escoltas en arco ---
    spawn_scheduler.add_spawn(
        spawn_time=12.5,
        factory=lambda: Enemy(
            context,
            x=w * 0.5,
            y=-35.0,
            sprite=enemy_sprite,
            hp=26,
            move_type=MoveSequence(
                [
                    (StraightMoveToTarget((w * 0.5, h * 0.20), 210.0), 1.3),
                    (NoMove(), 5.2),
                    (StraightMove(-90.0, 180.0, degrees=True), 4.0),
                ]
            ),
            shot_type=SpiralShot(
                bullet_sprite=bullet_red,
                speed=150.0,
                count=3,
                angle_step=20.0,
                cooldown=0.35,
                degrees=True,
            ),
        ),
    )
    for idx in range(2):
        spawn_scheduler.add_spawn(
            spawn_time=13.0 + idx * 1.1,
            factory=lambda: Enemy(
                context,
                x=-35.0,
                y=h * 0.22,
                sprite=enemy_sprite,
                hp=8,
                move_type=CurvingMove(0.0, 185.0, 18.0, degrees=True),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_blue,
                    speed=190.0,
                    count=3,
                    spread=40.0,
                    base_angle=90.0,
                    cooldown=1.1,
                    degrees=True,
                ),
            ),
        )
        spawn_scheduler.add_spawn(
            spawn_time=13.5 + idx * 1.1,
            factory=lambda: Enemy(
                context,
                x=w + 35.0,
                y=h * 0.22,
                sprite=enemy_sprite,
                hp=8,
                move_type=CurvingMove(180.0, 185.0, -18.0, degrees=True),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_blue,
                    speed=190.0,
                    count=3,
                    spread=40.0,
                    base_angle=90.0,
                    cooldown=1.1,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 4 (18.5s): Doble anillo lateral + interceptores rápidos ---
    for pos_x, offset_deg, exit_ang in [
        (w * 0.20, 0.0, 180.0),
        (w * 0.80, 18.0, 0.0),
    ]:
        spawn_scheduler.add_spawn(
            spawn_time=18.5,
            factory=lambda px=pos_x, off=offset_deg, ex=exit_ang: Enemy(
                context,
                x=px,
                y=-35.0,
                sprite=enemy_sprite,
                hp=18,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((px, h * 0.22), 210.0), 1.3),
                        (NoMove(), 4.8),
                        (StraightMove(ex, 190.0, degrees=True), 4.0),
                    ]
                ),
                shot_type=RadialShot(
                    bullet_sprite=bullet_blue,
                    speed=150.0,
                    count=10,
                    cooldown=1.25,
                    offset=off,
                    degrees=True,
                ),
            ),
        )
    for idx in range(3):
        from_left = idx % 2 == 0
        start_x = -35.0 if from_left else w + 35.0
        move_angle = 0.0 if from_left else 180.0
        spawn_scheduler.add_spawn(
            spawn_time=19.2 + idx * 0.9,
            factory=lambda sx=start_x, ang=move_angle: Enemy(
                context,
                x=sx,
                y=h * 0.12,
                sprite=enemy_sprite,
                hp=8,
                move_type=StraightMove(ang, 220.0, degrees=True),
                shot_type=AimedShot(
                    bullet_sprite=bullet_green,
                    target_pos=aim_target,
                    speed=205.0,
                    count=3,
                    spread=36.0,
                    cooldown=0.55,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 5 (24.0s): Torretas oscilantes + emisor radial central ---
    spawn_scheduler.add_spawn(
        spawn_time=24.0,
        factory=lambda: Enemy(
            context,
            x=w * 0.5,
            y=-35.0,
            sprite=enemy_sprite,
            hp=22,
            move_type=MoveSequence(
                [
                    (StraightMoveToTarget((w * 0.5, h * 0.26), 200.0), 1.4),
                    (NoMove(), 4.2),
                    (StraightMove(-90.0, 180.0, degrees=True), 4.0),
                ]
            ),
            shot_type=RadialShot(
                bullet_sprite=bullet_red,
                speed=155.0,
                count=12,
                cooldown=1.2,
                offset=0.0,
                degrees=True,
            ),
        ),
    )
    for pos_x, phase in [(w * 0.32, 0.0), (w * 0.68, pi)]:
        spawn_scheduler.add_spawn(
            spawn_time=24.2,
            factory=lambda px=pos_x, ph=phase: Enemy(
                context,
                x=px,
                y=-35.0,
                sprite=enemy_sprite,
                hp=16,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((px, h * 0.16), 200.0), 1.2),
                        (SinusoidalMove(0.0, 0.0, amplitude=45.0, frequency=0.45, phase=ph, degrees=True), 4.4),
                        (StraightMove(-90.0, 180.0, degrees=True), 4.0),
                    ]
                ),
                shot_type=AlternatingShot(
                    [
                        SpreadShot(
                            bullet_orange, speed=195.0, count=4, spread=54.0, base_angle=90.0, degrees=True
                        ),
                        SpreadShot(
                            bullet_orange, speed=195.0, count=5, spread=70.0, base_angle=90.0, degrees=True
                        ),
                    ],
                    cooldown=0.9,
                ),
            ),
        )

    # --- Oleada 6 (29.5s): Gemelos en espiral arriba (se retiran hacia arriba) ---
    for pos_x, spin_step, b_sprite in [
        (w * 0.28, 18.0, num_sprites[6]),
        (w * 0.72, -18.0, num_sprites[7]),
    ]:
        spawn_scheduler.add_spawn(
            spawn_time=29.5,
            factory=lambda px=pos_x, step=spin_step, spr=b_sprite: Enemy(
                context,
                x=px,
                y=-40.0,
                sprite=enemy_sprite,
                hp=36,
                move_type=MoveSequence(
                    [
                        (StraightMoveToTarget((px, h * 0.24), 190.0), 1.6),
                        (SinusoidalMove(90.0, 0.0, 40.0, 0.35, degrees=True), 8.5),
                        (StraightMove(-90.0, 170.0, degrees=True), 5.0),
                    ]
                ),
                shot_type=SpiralShot(
                    bullet_sprite=spr,
                    speed=165.0,
                    count=4,
                    angle_step=step,
                    cooldown=0.28,
                    degrees=True,
                ),
            ),
        )

    # --- Oleada 7 (39.5s): Carga rápida final antes del jefe ---
    for idx in range(6):
        from_left = idx % 2 == 0
        start_x = -30.0 if from_left else w + 30.0
        move_angle = 12.0 if from_left else 168.0
        spawn_scheduler.add_spawn(
            spawn_time=39.5 + idx * 0.5,
            factory=lambda sx=start_x, ang=move_angle: Enemy(
                context,
                x=sx,
                y=h * 0.14,
                sprite=enemy_sprite,
                hp=6,
                move_type=AcceleratingMove(ang, initial_speed=150.0, acceleration=110.0, max_speed=360.0, degrees=True),
                shot_type=SpreadShot(
                    bullet_sprite=bullet_green,
                    speed=205.0,
                    count=3,
                    spread=38.0,
                    base_angle=90.0,
                    cooldown=1.05,
                    degrees=True,
                ),
            ),
        )

    # --- Jefe Final (47.0s): Sudoku ---
    boss_phases = _build_boss_phases(boss_sprites, num_sprites, aim_target)
    spawn_scheduler.add_spawn(
        spawn_time=47.0,
        factory=lambda: Boss(
            context,
            w * 0.5,
            -90.0,
            MoveSequence(
                [
                    (StraightMoveToTarget((w * 0.5, h * 0.20), 140.0), 2.3),
                    (
                        CombinedMove(
                            SinusoidalMove(90.0, 0.0, 125.0, 0.08, degrees=True),
                            SinusoidalMove(0.0, 0.0, 22.0, 0.16),
                        ),
                        99999.0,
                    ),
                ]
            ),
            *boss_phases,
        ),
    )
