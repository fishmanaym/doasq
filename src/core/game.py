import pygame
from behaviors import MoveType, ShotType
from entities import Enemy, Player

from core.entity_manager import EntityManager
from core.game_context import GameContext


class Game:
    """Gestiona el ciclo principal del juego, eventos, actualización y dibujado."""

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        self.running = True
        self.context = GameContext(self.screen)

        self.player = Player(
            self.context,
            self.screen.get_width() / 2,
            self.screen.get_height() / 2,
            pygame.Surface((64, 64)),
        )
        self.entity_manager = EntityManager(player=self.player)
        self.entity_manager.add_enemy(
            Enemy(
                self.context, 0, 0, pygame.Surface((13, 13)), 10, MoveType(), ShotType()
            )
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
