import pygame

from entities.player import Player
from game_context import GameContext
from entities.enemy import Enemy
from move_types import MoveType
from shot_types import ShotType

if __name__ == "__main__":
    # pygame setup
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    running = True

    context = GameContext(screen)

    player = Player(context, screen.get_width() / 2, screen.get_height() / 2, pygame.Surface((64, 64)))
    enemy = Enemy(context, 0, 0, pygame.Surface((13,13)), 10, MoveType(), ShotType())

    while running:
        # poll for events
        # pygame.QUIT event means the user clicked X to close your window
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # fill the screen with a color to wipe away anything from last frame
        screen.fill("purple")

        keys = pygame.key.get_pressed()
        direction = (keys[context.right_key] - keys[context.left_key], keys[context.down_key] - keys[context.up_key])
        player.focused = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        player.move(direction)
        player.draw()

        enemy.act()
        enemy.draw()

        # flip() the display to put your work on screen
        pygame.display.flip()

        # limits FPS to 60
        # dt is delta time in seconds since last frame, used for framerate-
        # independent physics.
        context.update_dt()

    pygame.quit()
