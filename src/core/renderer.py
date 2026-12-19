import pygame

from entities import EntityManager

from .keybinds import ACTION_LABELS, BINDABLE_ACTIONS, Keybinds


class Renderer:
    LOGICAL_WIDTH = 1280
    LOGICAL_HEIGHT = 720
    MARGIN = 24
    LOGICAL_PLAYFIELD_HEIGHT = LOGICAL_HEIGHT - MARGIN * 2
    LOGICAL_PLAYFIELD_WIDTH = (LOGICAL_PLAYFIELD_HEIGHT * 6) // 7
    RESOLUTIONS: tuple[tuple[int, int], ...] = (
        (1280, 720),
        (1600, 900),
        (1920, 1080),
    )

    def __init__(
        self,
        width: int = LOGICAL_WIDTH,
        height: int = LOGICAL_HEIGHT,
        life_sprite: pygame.Surface | None = None,
        bg_sprite: pygame.Surface | None = None,
    ) -> None:
        self._life_sprite_raw: pygame.Surface | None = None
        self._life_sprite_scaled: pygame.Surface | None = None
        self._ui_scale: float = 1.0
        self.life_sprite = life_sprite
        self._bg_raw: pygame.Surface | None = bg_sprite
        self._playfield_bg: pygame.Surface | None = None
        self.playfield = pygame.Surface(
            (self.LOGICAL_PLAYFIELD_WIDTH, self.LOGICAL_PLAYFIELD_HEIGHT)
        )

        self.title_font = pygame.font.Font(None, 72)
        self.pause_font = pygame.font.Font(None, 54)
        self.button_font = pygame.font.Font(None, 44)
        self.hud_font = pygame.font.Font(None, 42)
        self.small_font = pygame.font.Font(None, 30)

        self.keybind_button_rects: dict[str, pygame.Rect] = {}
        self.resolution_button_rects: dict[tuple[int, int], pygame.Rect] = {}
        self.fullscreen_button_rect = pygame.Rect(0, 0, 1, 1)
        self.fullscreen = False
        self.windowed_size: tuple[int, int] = (width, height)
        self.music_vol_down_rect = pygame.Rect(0, 0, 1, 1)
        self.music_vol_up_rect = pygame.Rect(0, 0, 1, 1)
        self.sfx_vol_down_rect = pygame.Rect(0, 0, 1, 1)
        self.sfx_vol_up_rect = pygame.Rect(0, 0, 1, 1)
        self.reset_keybinds_button_rect = pygame.Rect(0, 0, 1, 1)
        self.settings_back_button_rect = pygame.Rect(0, 0, 1, 1)

        self.set_resolution(width, height)

    @property
    def life_sprite(self) -> pygame.Surface | None:
        return self._life_sprite_raw

    @life_sprite.setter
    def life_sprite(self, value: pygame.Surface | None) -> None:
        self._life_sprite_raw = value
        self._update_scaled_life_sprite()

    def _update_scaled_life_sprite(self) -> None:
        if self._life_sprite_raw is None:
            self._life_sprite_scaled = None
            return
        if abs(self._ui_scale - 1.0) < 1e-6:
            self._life_sprite_scaled = self._life_sprite_raw
            return
        w, h = self._life_sprite_raw.get_size()
        target_size = (
            max(1, round(w * self._ui_scale)),
            max(1, round(h * self._ui_scale)),
        )
        self._life_sprite_scaled = pygame.transform.smoothscale(
            self._life_sprite_raw, target_size
        )

    def _build_background(self, raw_bg: pygame.Surface) -> pygame.Surface:
        w, h = raw_bg.get_size()
        crop_x = int(w * 0.18)
        crop_y = int(h * 0.12)
        crop_rect = pygame.Rect(
            crop_x,
            crop_y,
            max(1, w - 2 * crop_x),
            max(1, h - 2 * crop_y),
        )
        cropped = raw_bg.subsurface(crop_rect).copy().convert()
        return pygame.transform.smoothscale(
            cropped,
            (self.playfield.get_width(), self.playfield.get_height()),
        )

    def set_background(self, bg_sprite: pygame.Surface | None) -> None:
        self._bg_raw = bg_sprite
        if self._bg_raw is not None and hasattr(self, "playfield"):
            self._playfield_bg = self._build_background(self._bg_raw)
        else:
            self._playfield_bg = None

    def set_resolution(
        self,
        width: int,
        height: int,
        *,
        fullscreen: bool | None = None,
    ) -> None:
        if fullscreen is not None:
            self.fullscreen = fullscreen

        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            width, height = self.screen.get_size()
        else:
            self.windowed_size = (width, height)
            self.screen = pygame.display.set_mode((width, height))

        self._ui_scale = height / self.LOGICAL_HEIGHT
        self._update_scaled_life_sprite()

        playfield_height = max(200, height - self.MARGIN * 2)
        playfield_width = max(200, (playfield_height * 6) // 7)
        self.playfield_rect = pygame.Rect(
            self.MARGIN, self.MARGIN, playfield_width, playfield_height
        )

        if self._bg_raw is not None:
            self._playfield_bg = self._build_background(self._bg_raw)

        hud_x = self.playfield_rect.right + self.MARGIN
        self.hud_rect = pygame.Rect(
            hud_x,
            self.MARGIN,
            max(120, width - hud_x - self.MARGIN),
            playfield_height,
        )
        self.background = pygame.Surface((width, height))

        btn_w, btn_h = 320, 70
        center_x = width // 2
        center_y = height // 2

        self.start_button_rect = pygame.Rect(
            center_x - btn_w // 2,
            center_y,
            btn_w,
            btn_h,
        )
        self.settings_button_rect = pygame.Rect(
            center_x - btn_w // 2,
            center_y + btn_h + 18,
            btn_w,
            btn_h,
        )
        self.quit_button_rect = pygame.Rect(
            center_x - btn_w // 2,
            center_y + (btn_h + 18) * 2,
            btn_w,
            btn_h,
        )

        ret_w, ret_h = 360, 76
        self.return_button_rect = pygame.Rect(
            center_x - ret_w // 2,
            center_y + 60,
            ret_w,
            ret_h,
        )

        res_w, res_h = 260, 66
        self.resume_button_rect = pygame.Rect(
            (playfield_width - res_w) // 2,
            (playfield_height - res_h) // 2 + 55,
            res_w,
            res_h,
        )
        self.pause_menu_button_rect = pygame.Rect(
            (playfield_width - res_w) // 2,
            (playfield_height - res_h) // 2 + 55 + res_h + 16,
            res_w,
            res_h,
        )

        self._build_settings_rects(width, height)
        self._draw_static_frame()

    def toggle_fullscreen(self) -> None:
        w, h = self.windowed_size
        self.set_resolution(w, h, fullscreen=not self.fullscreen)

    def _build_settings_rects(self, width: int, height: int) -> None:
        self.keybind_button_rects.clear()
        self.resolution_button_rects.clear()

        left_x = max(40, width // 14)
        row_start_y = max(120, height // 6)
        row_h = 42
        row_gap = 10

        for idx, action in enumerate(BINDABLE_ACTIONS):
            y = row_start_y + idx * (row_h + row_gap)
            self.keybind_button_rects[action] = pygame.Rect(left_x + 165, y, 170, row_h)

        reset_y = row_start_y + len(BINDABLE_ACTIONS) * (row_h + row_gap) + 10
        self.reset_keybinds_button_rect = pygame.Rect(left_x, reset_y, 240, 44)

        right_x = max(left_x + 380, width // 2 + 40)
        res_y = row_start_y + 34
        res_w, res_h = 140, 40
        for idx, res in enumerate(self.RESOLUTIONS):
            self.resolution_button_rects[res] = pygame.Rect(
                right_x + idx * (res_w + 10), res_y, res_w, res_h
            )

        fs_y = res_y + res_h + 12
        self.fullscreen_button_rect = pygame.Rect(right_x, fs_y, 260, 40)

        vol_base_y = fs_y + 105
        self.music_vol_down_rect = pygame.Rect(right_x + 170, vol_base_y, 44, 38)
        self.music_vol_up_rect = pygame.Rect(right_x + 295, vol_base_y, 44, 38)

        sfx_y = vol_base_y + 56
        self.sfx_vol_down_rect = pygame.Rect(right_x + 170, sfx_y, 44, 38)
        self.sfx_vol_up_rect = pygame.Rect(right_x + 295, sfx_y, 44, 38)

        self.settings_back_button_rect = pygame.Rect(
            (width - 260) // 2,
            height - 78,
            260,
            54,
        )

    def _draw_button(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        text: str,
        mouse_pos: tuple[int, int],
        *,
        font: pygame.font.Font | None = None,
        active: bool = False,
    ) -> None:
        used_font = font or self.button_font
        hovered = rect.collidepoint(mouse_pos)
        if active:
            btn_color = (135, 90, 235)
            border_color = (245, 235, 255)
        elif hovered:
            btn_color = (110, 75, 210)
            border_color = (220, 205, 255)
        else:
            btn_color = (75, 50, 150)
            border_color = (155, 135, 220)

        pygame.draw.rect(surface, btn_color, rect, border_radius=10)
        pygame.draw.rect(surface, border_color, rect, width=2, border_radius=10)

        label_surf = used_font.render(text, True, (255, 255, 255))
        label_rect = label_surf.get_rect(center=rect.center)
        surface.blit(label_surf, label_rect)

    def _draw_static_frame(self) -> None:
        self.background.fill((16, 16, 28))
        pygame.draw.rect(self.background, (140, 120, 200), self.playfield_rect, width=2)
        self._draw_hud_static()

    def _draw_hud_static(self) -> None:
        x = self.hud_rect.x + 28
        y = self.hud_rect.y + 28
        title = self.hud_font.render("Vidas", True, (235, 225, 255))
        self.background.blit(title, (x, y))

    def _draw_hp_bar(self, lives: int) -> None:
        if self._life_sprite_scaled is None:
            return
        x = self.hud_rect.x + round(28 * self._ui_scale)
        y = self.hud_rect.y + round(76 * self._ui_scale)
        spacing = self._life_sprite_scaled.get_width() + round(8 * self._ui_scale)
        for i in range(lives):
            self.screen.blit(self._life_sprite_scaled, (x + i * spacing, y))

    def _draw_playfield_pause_overlay(self, local_mouse_pos: tuple[int, int]) -> None:
        target = self.screen.subsurface(self.playfield_rect)
        overlay = pygame.Surface(self.playfield_rect.size, pygame.SRCALPHA)
        overlay.fill((12, 10, 24, 175))
        target.blit(overlay, (0, 0))

        text_surf = self.pause_font.render("Partida en pausa", True, (245, 240, 255))
        text_rect = text_surf.get_rect(
            center=(self.playfield_rect.width // 2, self.playfield_rect.height // 2 - 20)
        )
        target.blit(text_surf, text_rect)

        self._draw_button(target, self.resume_button_rect, "Reanudar", local_mouse_pos)
        self._draw_button(target, self.pause_menu_button_rect, "Volver al menú", local_mouse_pos)

    def render_menu(self, mouse_pos: tuple[int, int]) -> None:
        self.screen.fill((16, 16, 28))

        title_surf = self.title_font.render("doasq", True, (240, 235, 255))
        title_rect = title_surf.get_rect(
            center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 70)
        )
        self.screen.blit(title_surf, title_rect)

        self._draw_button(self.screen, self.start_button_rect, "Empezar partida", mouse_pos)
        self._draw_button(self.screen, self.settings_button_rect, "Ajustes", mouse_pos)
        self._draw_button(self.screen, self.quit_button_rect, "Salir", mouse_pos)

        pygame.display.flip()

    def render_settings(
        self,
        keybinds: Keybinds,
        rebinding_action: str | None,
        music_volume: float,
        sfx_volume: float,
        mouse_pos: tuple[int, int],
    ) -> None:
        self.screen.fill((16, 16, 28))

        header_surf = self.pause_font.render("Ajustes", True, (245, 240, 255))
        header_rect = header_surf.get_rect(center=(self.screen.get_width() // 2, 52))
        self.screen.blit(header_surf, header_rect)

        # Columna izquierda: Controles
        first_rect = self.keybind_button_rects[BINDABLE_ACTIONS[0]]
        ctrl_title = self.hud_font.render("Controles", True, (225, 210, 255))
        self.screen.blit(ctrl_title, (first_rect.x - 165, first_rect.y - 42))

        for action in BINDABLE_ACTIONS:
            rect = self.keybind_button_rects[action]
            label = ACTION_LABELS.get(action, action)
            lbl_surf = self.small_font.render(label, True, (235, 230, 250))
            self.screen.blit(lbl_surf, (rect.x - 165, rect.y + 10))

            if rebinding_action == action:
                key_text = "Pulsa tecla..."
                is_active = True
            else:
                key_code = getattr(keybinds, action)
                key_text = pygame.key.name(key_code).upper()
                is_active = False

            self._draw_button(
                self.screen,
                rect,
                key_text,
                mouse_pos,
                font=self.small_font,
                active=is_active,
            )

        self._draw_button(
            self.screen,
            self.reset_keybinds_button_rect,
            "Restaurar teclas",
            mouse_pos,
            font=self.small_font,
        )

        # Columna derecha: Pantalla y Volumen
        any_res_rect = next(iter(self.resolution_button_rects.values()))
        screen_title = self.hud_font.render("Pantalla", True, (225, 210, 255))
        self.screen.blit(screen_title, (any_res_rect.x, any_res_rect.y - 42))

        current_size = (self.screen.get_width(), self.screen.get_height())
        for res, rect in self.resolution_button_rects.items():
            self._draw_button(
                self.screen,
                rect,
                f"{res[0]}x{res[1]}",
                mouse_pos,
                font=self.small_font,
                active=(not self.fullscreen and res == current_size),
            )

        fs_label = "Pantalla completa: Sí" if self.fullscreen else "Pantalla completa: No"
        self._draw_button(
            self.screen,
            self.fullscreen_button_rect,
            fs_label,
            mouse_pos,
            font=self.small_font,
            active=self.fullscreen,
        )

        vol_title = self.hud_font.render("Volumen", True, (225, 210, 255))
        self.screen.blit(vol_title, (self.music_vol_down_rect.x - 170, self.music_vol_down_rect.y - 44))

        # Música
        m_lbl = self.small_font.render("Música", True, (235, 230, 250))
        self.screen.blit(m_lbl, (self.music_vol_down_rect.x - 170, self.music_vol_down_rect.y + 8))
        self._draw_button(self.screen, self.music_vol_down_rect, "-", mouse_pos, font=self.small_font)
        m_val = self.small_font.render(f"{int(music_volume * 100)}%", True, (255, 255, 255))
        self.screen.blit(m_val, (self.music_vol_down_rect.right + 14, self.music_vol_down_rect.y + 8))
        self._draw_button(self.screen, self.music_vol_up_rect, "+", mouse_pos, font=self.small_font)

        # Efectos
        s_lbl = self.small_font.render("Efectos", True, (235, 230, 250))
        self.screen.blit(s_lbl, (self.sfx_vol_down_rect.x - 170, self.sfx_vol_down_rect.y + 8))
        self._draw_button(self.screen, self.sfx_vol_down_rect, "-", mouse_pos, font=self.small_font)
        s_val = self.small_font.render(f"{int(sfx_volume * 100)}%", True, (255, 255, 255))
        self.screen.blit(s_val, (self.sfx_vol_down_rect.right + 14, self.sfx_vol_down_rect.y + 8))
        self._draw_button(self.screen, self.sfx_vol_up_rect, "+", mouse_pos, font=self.small_font)

        self._draw_button(
            self.screen,
            self.settings_back_button_rect,
            "Volver",
            mouse_pos,
            font=self.button_font,
        )

        pygame.display.flip()

    def render_end_screen(self, victory: bool, mouse_pos: tuple[int, int]) -> None:
        self.screen.fill((16, 16, 28))

        message = "¡VICTORIA!" if victory else "DERROTA"
        text_color = (150, 255, 190) if victory else (255, 110, 130)

        title_surf = self.title_font.render(message, True, text_color)
        title_rect = title_surf.get_rect(
            center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 70)
        )
        self.screen.blit(title_surf, title_rect)

        self._draw_button(self.screen, self.return_button_rect, "Volver al menú", mouse_pos)

        pygame.display.flip()

    def render(self, entity_manager: EntityManager, lives: int, *, paused: bool = False, mouse_pos: tuple[int, int] = (0, 0)) -> None:
        self.screen.blit(self.background, (0, 0))
        self._draw_hp_bar(lives)
        self.playfield.fill((245, 244, 238))
        if self._playfield_bg is not None:
            self.playfield.blit(self._playfield_bg, (0, 0))
        entity_manager.draw()

        if self.playfield.get_size() == self.playfield_rect.size:
            self.screen.blit(self.playfield, self.playfield_rect.topleft)
        else:
            scaled_playfield = pygame.transform.smoothscale(
                self.playfield, self.playfield_rect.size
            )
            self.screen.blit(scaled_playfield, self.playfield_rect.topleft)

        if paused:
            local_mouse = (mouse_pos[0] - self.playfield_rect.x, mouse_pos[1] - self.playfield_rect.y)
            self._draw_playfield_pause_overlay(local_mouse)

        pygame.display.flip()
