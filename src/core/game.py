from math import pi

import pygame

from behaviors.shot_types import StraightShot
from entities import EntityManager, Player

from .assets import AssetManager, PhasedSpriteId, SpriteId
from .enemy_loader import load_enemies
from .game_context import GameContext
from .keybinds import Keybinds
from .renderer import Renderer
from .spawn_scheduler import SpawnScheduler


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.running = True
        self.renderer = Renderer(width, height)
        playfield = self.renderer.playfield
        self.context = GameContext(playfield)
        self.keybinds = Keybinds()

        asset_manager = AssetManager()
        self.player_sprite = asset_manager.get_sprite(SpriteId.PLAYER, size=(27, 75))
        self.enemy_sprite = asset_manager.get_sprite(SpriteId.ENEMY, size=(75, 42))
        self.bullet_sprite = asset_manager.get_sprite(SpriteId.BULLET, size=(15, 15))
        self.boss_sprites = asset_manager.get_sprites(PhasedSpriteId.SUDOKU, size=(174, 174))

        self.player = Player(
            self.context,
            playfield.get_width() / 2,
            playfield.get_height() / 2,
            self.player_sprite,
            shot_type=StraightShot(
                bullet_sprite=self.bullet_sprite,
                angle=(-pi) / 2,
                speed=200.0,
                degrees=False,
                from_player=True,
            ),
            cooldown=0.5,
        )
        self.entity_manager = EntityManager(player=self.player)

        # Hay que reorganizar cosas porque el player necesita el playfield que
        # genera el renderer y el renderer necesita al player.
        # De momento se queda asi pero me parece una mierda
        self.renderer.player = self.player
        self.renderer.life_sprite = asset_manager.get_sprite(SpriteId.LIFE, size=(64, 64))

        self.spawn_scheduler = SpawnScheduler(self.entity_manager)

        load_enemies(
            self.spawn_scheduler,
            self.context,
            self.enemy_sprite,
            self.bullet_sprite,
            playfield,
            self.boss_sprites,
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
