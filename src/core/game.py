from math import pi
from typing import Literal

import pygame

from behaviors.shot_types import StraightShot
from entities import EntityManager, Player

from .assets import AssetManager, SpriteId
from .audio_manager import AudioManager
from .enemy_loader import load_enemies
from .game_context import GameContext
from .keybinds import Keybinds
from .renderer import Renderer
from .spawn_scheduler import SpawnScheduler

GameState = Literal["menu", "playing"]


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.running = True
        self.state: GameState = "menu"
        self.renderer = Renderer(width, height)
        playfield = self.renderer.playfield
        self.context = GameContext(playfield)
        self.keybinds = Keybinds()

        asset_manager = AssetManager()
        self.player_sprite = asset_manager.get_sprite(SpriteId.PLAYER, size=(27, 75))
        self.bullet_sprite = asset_manager.get_sprite(SpriteId.BULLET, size=(15, 15))
        self.renderer.life_sprite = asset_manager.get_sprite(SpriteId.LIFE, size=(64, 64))

        self.audio_manager = AudioManager(asset_manager)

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
        self.spawn_scheduler = SpawnScheduler(self.entity_manager)

        load_enemies(
            self.spawn_scheduler,
            self.context,
            playfield,
            asset_manager,
        )


    def start_game(self) -> None:
        self.context.start_run()
        self.state = "playing"

    def _is_start_menu_event(self, event: pygame.event.Event) -> bool:
        clicked_start_button = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.renderer.start_button_rect.collidepoint(event.pos)
        )
        pressed_start_key = (
            event.type == pygame.KEYDOWN
            and event.key in (pygame.K_RETURN, pygame.K_SPACE)
        )
        return clicked_start_button or pressed_start_key

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.state == "menu" and self._is_start_menu_event(event):
                self.start_game()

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
        self.context.advance_game_time()
        self.spawn_scheduler.check_spawn(self.context.elapsed_time)
        self.entity_manager.update()

    def draw(self) -> None:
        if self.state == "menu":
            self.renderer.render_menu(pygame.mouse.get_pos())
        else:
            self.renderer.render(self.entity_manager, lives=self.player.lives)

    def run(self) -> None:
        self.audio_manager.start_music()
        while self.running:
            self.context.tick()
            self.handle_events()
            if self.state == "playing":
                self.handle_input()
                self.update()

            self.draw()

        pygame.quit()
