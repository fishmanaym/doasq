from entities.enemy import Enemy
from entities.player import Player


class EntityManager:
    """Almacena y gestiona todas las entidades activas del juego."""

    def __init__(self, player: Player | None = None) -> None:
        self.player = player
        self.enemies: list[Enemy] = []

    def add_enemy(self, enemy: Enemy) -> None:
        self.enemies.append(enemy)

    def add_enemies(self, enemies: list[Enemy]) -> None:
        self.enemies.extend(enemies)

    def remove_enemy(self, enemy: Enemy) -> None:
        if enemy in self.enemies:
            self.enemies.remove(enemy)

    def update(self) -> None:
        for enemy in self.enemies:
            enemy.act()

        self.enemies = [enemy for enemy in self.enemies if enemy.is_alive]

    def draw(self) -> None:
        if self.player is not None:
            self.player.draw()

        for enemy in self.enemies:
            enemy.draw()

    def clear(self) -> None:
        self.enemies.clear()
