from math import pi

import pygame

from behaviors.move_types import MoveToTarget, SinusoidalMove, StraightMove
from behaviors.shot_types import BasicShot, RadialShot, SpreadShot
from entities import Enemy, EntityManager, Player

from .assets import AssetManager, SpriteId
from .game_context import GameContext
from .keybinds import Keybinds
from .renderer import Renderer
from .spawn_scheduler import SpawnScheduler, v_pattern_positions


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.running = True
        self.renderer = Renderer(width, height)
        playfield = self.renderer.playfield
        self.context = GameContext(playfield)
        self.keybinds = Keybinds

        asset_manager = AssetManager()
        self.player_sprite = asset_manager.get_sprite(SpriteId.PLAYER, size=(27, 75))
        self.enemy_sprite = asset_manager.get_sprite(SpriteId.ENEMY, size=(75, 42))
        self.bullet_sprite = asset_manager.get_sprite(SpriteId.BULLET, size=(15, 15))

        self.player = Player(
            self.context,
            playfield.get_width() / 2,
            playfield.get_height() / 2,
            self.player_sprite,
            shot_type=BasicShot(
                bullet_sprite=self.bullet_sprite,
                angle=(-pi) / 2,
                speed=200.0,
                degrees=False,
                from_player=True,
            ),
            cooldown=0.5,
        )
        self.entity_manager = EntityManager(player=self.player)
        self.spawn_scheduler = SpawnScheduler(self.entity_manager)

        # Sample single enemy spawn
        self.spawn_scheduler.add_spawn(
            spawn_time=5.0,
            factory=lambda: Enemy(
                self.context,
                x=playfield.get_width(),
                y=100.0,
                sprite=self.enemy_sprite,
                hp=10,
                move_type=SinusoidalMove(pi, 500, 70, 1.5),
                shot_type=SpreadShot(
                    bullet_sprite=self.bullet_sprite,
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
        self.spawn_scheduler.add_wave(
            spawn_time=15.0,
            factories=[
                lambda x=x, y=y: Enemy(
                    self.context,
                    x=x,
                    y=y,
                    sprite=self.enemy_sprite,
                    hp=10,
                    move_type=StraightMove(0, 100),
                    shot_type=BasicShot(
                        bullet_sprite=self.bullet_sprite,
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
        self.spawn_scheduler.add_wave(
            spawn_time=20.0,
            factories=[
                lambda x=x, y=y: Enemy(
                    self.context,
                    x=x,
                    y=y,
                    sprite=self.enemy_sprite,
                    hp=10,
                    move_type=MoveToTarget((-50, 200), 1000),
                    shot_type=RadialShot(
                        bullet_sprite=self.bullet_sprite,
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

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def handle_input(self) -> None:
        keys = pygame.key.get_pressed()
        direction = (
            keys[self.keybinds.right_key] - keys[self.keybinds.left_key],
            keys[self.keybinds.down_key] - keys[self.keybinds.up_key],
        )
        self.player.focused = keys[self.keybinds.focus_key]
        self.player.move(direction)

        self.player.shooting = keys[self.keybinds.shot_key]

    def update(self) -> None:
        self.spawn_scheduler.check_spawn(self.context.elapsed_time)
        self.entity_manager.update()

    def draw(self) -> None:
        self.renderer.render(self.entity_manager)

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update()
            self.draw()
            self.context.update_dt()

        pygame.quit()
