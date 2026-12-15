import pygame

from entities import EntityManager, Player


class Renderer:
    LOGICAL_WIDTH = 1280
    LOGICAL_HEIGHT = 720
    MARGIN = 24

    def __init__(
        self,
        width: int = LOGICAL_WIDTH,
        height: int = LOGICAL_HEIGHT,
        player: Player | None = None,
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
        self.hud_font = pygame.font.Font(None, 42)
        self.background = pygame.Surface((width, height))
        self.player = player
        self.life_sprite = life_sprite

        self._draw_static_frame()

    def _draw_static_frame(self) -> None:
        self.background.fill((16, 16, 28))
        pygame.draw.rect(self.background, (140, 120, 200), self.playfield_rect, width=2)
        self._draw_hud_static()
        self.screen.blit(self.background, (0, 0))
        pygame.display.flip()

    def _draw_hud_static(self) -> None:
        x = self.hud_rect.x + 28
        y = self.hud_rect.y + 28
        title = self.hud_font.render("Vidas", True, (235, 225, 255))
        self.background.blit(title, (x, y))

    def _draw_hp_bar(self) -> None:
        if self.player is None or self.life_sprite is None:
            return
        x = self.hud_rect.x + 28
        y = self.hud_rect.y + 76
        spacing = self.life_sprite.get_width() + 8
        for i in range(self.player.lives):
            self.screen.blit(self.life_sprite, (x + i * spacing, y))

    def render(self, entity_manager: EntityManager) -> None:
        self.screen.blit(self.background, (0, 0))
        self._draw_hp_bar()
        self.playfield.fill("purple")
        entity_manager.draw()
        self.screen.blit(self.playfield, self.playfield_rect.topleft)
        pygame.display.flip()
