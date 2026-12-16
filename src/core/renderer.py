import pygame

from entities import EntityManager


class Renderer:
    LOGICAL_WIDTH = 1280
    LOGICAL_HEIGHT = 720
    MARGIN = 24

    def __init__(
        self,
        width: int = LOGICAL_WIDTH,
        height: int = LOGICAL_HEIGHT,
        life_sprite: pygame.Surface | None = None,
    ) -> None:
        self.screen = pygame.display.set_mode((width, height))

        playfield_height = height - self.MARGIN * 2
        playfield_width = (playfield_height * 6) // 7
        self.playfield = pygame.Surface((playfield_width, playfield_height))
        self.playfield_rect = pygame.Rect(
            self.MARGIN, self.MARGIN, playfield_width, playfield_height
        )

        hud_x = self.playfield_rect.right + self.MARGIN
        self.hud_rect = pygame.Rect(
            hud_x,
            self.MARGIN,
            width - hud_x - self.MARGIN,
            playfield_height,
        )
        self.title_font = pygame.font.Font(None, 72)
        self.button_font = pygame.font.Font(None, 44)
        self.hud_font = pygame.font.Font(None, 42)
        self.background = pygame.Surface((width, height))
        self.life_sprite = life_sprite

        btn_w, btn_h = 320, 76
        self.start_button_rect = pygame.Rect(
            (width - btn_w) // 2,
            (height - btn_h) // 2 + 40,
            btn_w,
            btn_h,
        )

        ret_w, ret_h = 360, 76
        self.return_button_rect = pygame.Rect(
            (width - ret_w) // 2,
            (height - ret_h) // 2 + 60,
            ret_w,
            ret_h,
        )

        self._draw_static_frame()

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
        if self.life_sprite is None:
            return
        x = self.hud_rect.x + 28
        y = self.hud_rect.y + 76
        spacing = self.life_sprite.get_width() + 8
        for i in range(lives):
            self.screen.blit(self.life_sprite, (x + i * spacing, y))

    def render_menu(self, mouse_pos: tuple[int, int]) -> None:
        self.screen.fill((16, 16, 28))

        title_surf = self.title_font.render("doasq", True, (240, 235, 255))
        title_rect = title_surf.get_rect(
            center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 70)
        )
        self.screen.blit(title_surf, title_rect)

        hovered = self.start_button_rect.collidepoint(mouse_pos)
        btn_color = (110, 75, 210) if hovered else (75, 50, 150)
        border_color = (220, 205, 255) if hovered else (155, 135, 220)

        pygame.draw.rect(self.screen, btn_color, self.start_button_rect, border_radius=10)
        pygame.draw.rect(self.screen, border_color, self.start_button_rect, width=2, border_radius=10)

        label_surf = self.button_font.render("Empezar partida", True, (255, 255, 255))
        label_rect = label_surf.get_rect(center=self.start_button_rect.center)
        self.screen.blit(label_surf, label_rect)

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

        hovered = self.return_button_rect.collidepoint(mouse_pos)
        btn_color = (110, 75, 210) if hovered else (75, 50, 150)
        border_color = (220, 205, 255) if hovered else (155, 135, 220)

        pygame.draw.rect(self.screen, btn_color, self.return_button_rect, border_radius=10)
        pygame.draw.rect(self.screen, border_color, self.return_button_rect, width=2, border_radius=10)

        label_surf = self.button_font.render("Volver al menú", True, (255, 255, 255))
        label_rect = label_surf.get_rect(center=self.return_button_rect.center)
        self.screen.blit(label_surf, label_rect)

        pygame.display.flip()

    def render(self, entity_manager: EntityManager, lives: int) -> None:
        self.screen.blit(self.background, (0, 0))
        self._draw_hp_bar(lives)
        self.playfield.fill("purple")
        entity_manager.draw()
        self.screen.blit(self.playfield, self.playfield_rect.topleft)
        pygame.display.flip()
