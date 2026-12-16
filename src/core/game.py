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

GameState = Literal["menu", "playing", "paused", "victory", "defeat"]


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.running = True
        self.state: GameState = "menu"
        self.renderer = Renderer(width, height)
        self._playfield = self.renderer.playfield
        self.context = GameContext(self._playfield)
        self.keybinds = Keybinds()

        self._asset_manager = AssetManager()
        self.player_sprite = self._asset_manager.get_sprite(SpriteId.PLAYER, size=(27, 75))
        self.bullet_sprite = self._asset_manager.get_sprite(SpriteId.BULLET, size=(15, 15))
        self.renderer.life_sprite = self._asset_manager.get_sprite(SpriteId.LIFE, size=(64, 64))

        self.audio_manager = AudioManager(self._asset_manager)
        self._setup_run()

    def _setup_run(self) -> None:
        """Crea nuevas instancias de jugador, entidades y spawns para una partida limpia."""
        self.player = Player(
            self.context,
            self._playfield.get_width() / 2,
            self._playfield.get_height() / 2,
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
            self._playfield,
            self._asset_manager,
        )


    def start_game(self) -> None:
        self._setup_run()
        self.context.start_run()
        self.state = "playing"

    def reset_to_menu(self) -> None:
        """Resetea por completo la partida y vuelve al menú inicial."""
        self.entity_manager.clear()
        self._setup_run()
        self.context.start_run()
        self.state = "menu"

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

    def _is_return_menu_event(self, event: pygame.event.Event) -> bool:
        clicked_return_button = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.renderer.return_button_rect.collidepoint(event.pos)
        )
        pressed_return_key = (
            event.type == pygame.KEYDOWN
            and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)
        )
        return clicked_return_button or pressed_return_key

    def _is_resume_pause_event(self, event: pygame.event.Event) -> bool:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        local_pos = (event.pos[0] - self.renderer.playfield_rect.x, event.pos[1] - self.renderer.playfield_rect.y)
        return self.renderer.resume_button_rect.collidepoint(local_pos)

    def _toggle_pause(self) -> None:
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.context.clock.tick(60)
            self.state = "playing"

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.state in ("playing", "paused"):
                    self._toggle_pause()
            elif self.state == "paused" and self._is_resume_pause_event(event):
                self._toggle_pause()
            elif self.state == "menu" and self._is_start_menu_event(event):
                self.start_game()
            elif self.state in ("victory", "defeat") and self._is_return_menu_event(event):
                self.reset_to_menu()

    def handle_input(self) -> None:
        keys = pygame.key.get_pressed()
        direction = (
            keys[self.keybinds.right_key] - keys[self.keybinds.left_key],
            keys[self.keybinds.down_key] - keys[self.keybinds.up_key],
        )
        self.player.focused = keys[self.keybinds.focus_key]
        self.player.move(direction)

        self.player.shooting = keys[self.keybinds.shot_key]

    def _check_end_conditions(self) -> None:
        if self.player.lives <= 0:
            self.state = "defeat"
        elif self.entity_manager.boss is not None and self.entity_manager.boss.is_completed:
            self.state = "victory"

    def update(self) -> None:
        self.context.advance_game_time()
        self.spawn_scheduler.check_spawn(self.context.elapsed_time)
        self.entity_manager.update()
        self._check_end_conditions()

    def draw(self) -> None:
        mouse_pos = pygame.mouse.get_pos()
        if self.state == "menu":
            self.renderer.render_menu(mouse_pos)
        elif self.state in ("victory", "defeat"):
            self.renderer.render_end_screen(victory=(self.state == "victory"), mouse_pos=mouse_pos)
        else:
            self.renderer.render(
                self.entity_manager,
                lives=self.player.lives,
                paused=(self.state == "paused"),
                mouse_pos=mouse_pos,
            )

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
