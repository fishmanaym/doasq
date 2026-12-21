from math import pi
from typing import Literal

import pygame

from behaviors.shot_types import RandomSpriteShot, StraightShot
from entities import EntityManager, Player

from .assets import AssetManager, SpriteId
from .audio_manager import AudioManager
from .enemy_loader import load_enemies
from .game_context import GameContext
from .keybinds import Keybinds
from .renderer import Renderer
from .settings_manager import SettingsManager
from .spawn_scheduler import SpawnScheduler

GameState = Literal["menu", "playing", "paused", "victory", "defeat", "settings"]
VOLUME_STEP = 0.1


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self) -> None:
        pygame.init()
        self.running = True
        self.state: GameState = "menu"
        self.settings_manager = SettingsManager()
        saved_settings = self.settings_manager.load()
        saved_w, saved_h = saved_settings["windowed_size"]
        self.renderer = Renderer(
            saved_w,
            saved_h,
            fullscreen=saved_settings["fullscreen"],
        )
        self.renderer.render_menu(pygame.mouse.get_pos())
        pygame.event.pump()
        self._playfield = self.renderer.playfield
        self.context = GameContext(self._playfield)
        self.keybinds = Keybinds(**saved_settings["keybinds"])
        self.rebinding_action: str | None = None

        self._asset_manager = AssetManager()
        self.renderer.set_background(self._asset_manager.get_sprite(SpriteId.BACKGROUND))
        self.player_sprite = self._asset_manager.get_sprite(SpriteId.PLAYER, size=(27, 75))
        self.player_bullet_sprites = [
            self._asset_manager.get_text_sprite(str(n), size=(15, 15))
            for n in range(1, 10)
        ]
        self.renderer.life_sprite = self._asset_manager.get_sprite(SpriteId.LIFE, size=(64, 64))

        self.audio_manager = AudioManager(self._asset_manager)
        self.audio_manager.set_music_volume(saved_settings["music_volume"])
        self.audio_manager.set_sfx_volume(saved_settings["sfx_volume"])
        self._setup_run()

    def _setup_run(self) -> None:
        """Crea nuevas instancias de jugador, entidades y spawns para una partida limpia."""
        self._playfield = self.renderer.playfield
        self.player = Player(
            self.context,
            self._playfield.get_width() / 2,
            self._playfield.get_height() / 2,
            self.player_sprite,
            shot_type=RandomSpriteShot(
                StraightShot(
                    bullet_sprite=self.player_bullet_sprites[0],
                    angle=(-pi) / 2,
                    speed=1200.0,
                    cooldown=0.1,
                    degrees=False,
                    from_player=True,
                ),
                self.player_bullet_sprites,
            ),
        )
        self.entity_manager = EntityManager(player=self.player, audio_manager=self.audio_manager,)
        self.spawn_scheduler = SpawnScheduler(self.entity_manager)

        load_enemies(
            self.spawn_scheduler,
            self.context,
            self._playfield,
            self._asset_manager,
            target_pos=lambda: (self.player.x, self.player.y),
        )


    def start_game(self) -> None:
        self.rebinding_action = None
        self._setup_run()
        self.context.start_run()
        self.state = "playing"

    def reset_to_menu(self) -> None:
        """Resetea por completo la partida y vuelve al menú inicial."""
        self.rebinding_action = None
        self.entity_manager.clear()
        self._setup_run()
        self.context.start_run()
        self.state = "menu"

    def open_settings(self) -> None:
        self.rebinding_action = None
        self.state = "settings"

    def back_to_menu(self) -> None:
        self.rebinding_action = None
        self.state = "menu"

    def _save_settings(self) -> None:
        self.settings_manager.save(self.keybinds, self.audio_manager, self.renderer)

    def change_resolution(self, width: int, height: int) -> None:
        self.renderer.set_resolution(width, height, fullscreen=False)
        self._playfield = self.renderer.playfield
        self.context.set_screen(self._playfield)
        self._save_settings()

    def toggle_fullscreen(self) -> None:
        self.renderer.toggle_fullscreen()
        self._playfield = self.renderer.playfield
        self.context.set_screen(self._playfield)
        self._save_settings()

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

    def _is_open_settings_event(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.renderer.settings_button_rect.collidepoint(event.pos)
        )

    def _is_quit_menu_event(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.renderer.quit_button_rect.collidepoint(event.pos)
        )

    def _handle_settings_click(self, pos: tuple[int, int]) -> None:
        if self.renderer.settings_back_button_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.back_to_menu()
            return

        for action, rect in self.renderer.keybind_button_rects.items():
            if rect.collidepoint(pos):
                self.audio_manager.play_sfx("button_click")
                self.rebinding_action = action
                return

        if self.renderer.reset_keybinds_button_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.keybinds.reset_defaults()
            self._save_settings()
            return

        for res, rect in self.renderer.resolution_button_rects.items():
            if rect.collidepoint(pos):
                self.audio_manager.play_sfx("button_click")
                self.change_resolution(res[0], res[1])
                return

        if self.renderer.fullscreen_button_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.toggle_fullscreen()
            return

        if self.renderer.music_vol_down_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.audio_manager.set_music_volume(self.audio_manager.music_volume - VOLUME_STEP)
            self._save_settings()
        elif self.renderer.music_vol_up_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.audio_manager.set_music_volume(self.audio_manager.music_volume + VOLUME_STEP)
            self._save_settings()
        elif self.renderer.sfx_vol_down_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.audio_manager.set_sfx_volume(self.audio_manager.sfx_volume - VOLUME_STEP)
            self._save_settings()
        elif self.renderer.sfx_vol_up_rect.collidepoint(pos):
            self.audio_manager.play_sfx("button_click")
            self.audio_manager.set_sfx_volume(self.audio_manager.sfx_volume + VOLUME_STEP)
            self._save_settings()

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

    def _playfield_click_pos(self, event: pygame.event.Event) -> tuple[int, int] | None:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None
        return self.renderer.to_playfield_pos(event.pos)

    def _toggle_pause(self) -> None:
        if self.state == "playing":
            self.state = "paused"
            self.audio_manager.play_sfx("pause")
        elif self.state == "paused":
            self.audio_manager.play_sfx("button_click")
            self.context.resume()
            self.state = "playing"

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F11
                and not (self.state == "settings" and self.rebinding_action is not None)
            ):
                self.toggle_fullscreen()
                continue

            if self.state == "settings":
                if self.rebinding_action is not None:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.rebinding_action = None
                        else:
                            self.keybinds.rebind(self.rebinding_action, event.key)
                            self.rebinding_action = None
                            self._save_settings()
                    continue

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.back_to_menu()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_settings_click(event.pos)
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.state in ("playing", "paused"):
                    self._toggle_pause()
            elif self.state == "paused":
                local_pos = self._playfield_click_pos(event)
                if local_pos is not None:
                    if self.renderer.resume_button_rect.collidepoint(local_pos):
                        self._toggle_pause()
                    elif self.renderer.pause_menu_button_rect.collidepoint(local_pos):
                        self.audio_manager.play_sfx("button_click")
                        self.reset_to_menu()
            elif self.state == "menu":
                if self._is_open_settings_event(event):
                    self.audio_manager.play_sfx("button_click")
                    self.open_settings()
                elif self._is_quit_menu_event(event):
                    self.audio_manager.play_sfx("button_click")
                    self.running = False
                elif self._is_start_menu_event(event):
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.audio_manager.play_sfx("button_click")
                    self.start_game()
            elif self.state in ("victory", "defeat") and self._is_return_menu_event(event):
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.audio_manager.play_sfx("button_click")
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
        if not self.player.is_alive:
            self.state = "defeat"
            self.audio_manager.play_sfx("defeat")
        elif self.entity_manager.boss is not None and self.entity_manager.boss.is_completed:
            self.state = "victory"
            self.audio_manager.play_sfx("victory")

    def update(self) -> None:
        self.context.advance_game_time()
        self.spawn_scheduler.check_spawn(self.context.elapsed_time)
        self.entity_manager.update()
        self._check_end_conditions()

    def draw(self) -> None:
        mouse_pos = pygame.mouse.get_pos()
        if self.state == "menu":
            self.renderer.render_menu(mouse_pos)
        elif self.state == "settings":
            self.renderer.render_settings(
                self.keybinds,
                self.rebinding_action,
                self.audio_manager.music_volume,
                self.audio_manager.sfx_volume,
                mouse_pos,
            )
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

        self._save_settings()
        pygame.quit()
