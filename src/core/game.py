from math import pi

import pygame

from behaviors import BasicShot, MoveToTarget, NoShot, SinusoidalMove, StraightMove
from core.assets import load_sprite
from core.entity_manager import EntityManager
from core.game_context import GameContext
from core.spawn_scheduler import SpawnScheduler, v_pattern_positions
from entities import Enemy, Player


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        self.running = True
        self.context = GameContext(self.screen)

        self.player_sprite = load_sprite("src/assets/images/pencil.png", size=(37, 100))
        self.enemy_sprite = load_sprite("src/assets/images/eraser.png", size=(100, 55))
        self.bullet_sprite = load_sprite("src/assets/images/shot.png", size=(30, 30))

        self.player = Player(
            self.context,
            self.screen.get_width() / 2,
            self.screen.get_height() / 2,
            self.player_sprite,
        )
        self.entity_manager = EntityManager(player=self.player)
        self.context.entity_manager = self.entity_manager
        self.spawn_scheduler = SpawnScheduler(self.entity_manager)

        # Sample single enemy spawn
        self.spawn_scheduler.add_spawn(
            spawn_time=5.0,
            factory=lambda: Enemy(
                self.context,
                x=self.screen.get_width(),
                y=100.0,
                sprite=self.enemy_sprite,
                hp=10,
                move_type=SinusoidalMove(pi, 1500, 70, 1.5),
                shot_type=BasicShot(
                    bullet_sprite=self.bullet_sprite,
                    bullet_move_type=StraightMove(0, 300),
                    cooldown=1.0,
                ),
            ),
        )

        # Sample enemy spawn wave in a V pattern (point_down=True)
        positions = v_pattern_positions(
            center_x=self.screen.get_width() / 2,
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
                    shot_type=NoShot(),
                )
                for x, y in positions
            ],
        )

        # Sample enemy spawn wave in a ∧ pattern (point_down=False)
        positions = v_pattern_positions(
            center_x=self.screen.get_width() / 2,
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
                    move_type=MoveToTarget((15, 15), 1000),
                    shot_type=NoShot(),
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
            keys[self.context.right_key] - keys[self.context.left_key],
            keys[self.context.down_key] - keys[self.context.up_key],
        )
        self.player.focused = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        self.player.move(direction)

    def update(self) -> None:
        self.spawn_scheduler.check_spawn(self.context.elapsed_time)
        self.entity_manager.update()

    def draw(self) -> None:
        self.screen.fill("purple")
        self.entity_manager.draw()
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update()
            self.draw()
            self.context.update_dt()

        pygame.quit()
