from entities.bullet import Bullet
from entities.enemy import Enemy
from entities.player import Player


class EntityManager:
    """Almacena y gestiona todas las entidades activas del juego."""

    def __init__(self, player: Player | None = None) -> None:
        self.player = player
        self.enemies: list[Enemy] = []
        self.bullets: list[Bullet] = []

    def add_enemy(self, enemy: Enemy) -> None:
        self.enemies.append(enemy)

    def add_enemies(self, enemies: list[Enemy]) -> None:
        self.enemies.extend(enemies)

    def remove_enemy(self, enemy: Enemy) -> None:
        if enemy in self.enemies:
            self.enemies.remove(enemy)

    def add_bullet(self, bullet: Bullet) -> None:
        self.bullets.append(bullet)

    def update(self) -> None:
        if self.player is not None:
            self.bullets.extend(self.player.act())

        for enemy in self.enemies:
            self.bullets.extend(enemy.act())

        for bullet in self.bullets:
            bullet.update()

        self.enemies = [enemy for enemy in self.enemies if enemy.is_alive]

        self.bullets = [bullet for bullet in self.bullets if bullet.is_alive]

    def draw(self) -> None:
        if self.player is not None:
            self.player.draw()

        for enemy in self.enemies:
            enemy.draw()

        for bullet in self.bullets:
            bullet.draw()

    def clear(self) -> None:
        self.enemies.clear()
        self.bullets.clear()
