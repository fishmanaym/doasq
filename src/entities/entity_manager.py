from .boss import Boss
from .bullet import Bullet
from .enemy import Enemy
from .player import Player


class EntityManager:
    """Almacena y gestiona todas las entidades activas del juego."""

    def __init__(self, player: Player | None = None) -> None:
        self.player = player
        self.enemies: list[Enemy] = []
        self.bullets: list[Bullet] = []
        self.boss: Boss | None = None

    def add_enemy(self, enemy: Enemy) -> None:
        self.enemies.append(enemy)
        if isinstance(enemy, Boss):
            self.boss = enemy

    def add_enemies(self, enemies: list[Enemy]) -> None:
        self.enemies.extend(enemies)
        for enemy in enemies:
            if isinstance(enemy, Boss):
                self.boss = enemy

    def remove_enemy(self, enemy: Enemy) -> None:
        if enemy in self.enemies:
            self.enemies.remove(enemy)

    def add_bullet(self, bullet: Bullet) -> None:
        self.bullets.append(bullet)

    def _check_collisions(self) -> None:
        # Balas del jugador hacia los enemigos
        for bullet in self.bullets:
            if not bullet.is_alive or not bullet.from_player:
                continue

            bullet_rect = bullet.get_rect()
            for enemy in self.enemies:
                if not enemy.is_alive:
                    continue

                if bullet_rect.colliderect(enemy.get_rect()):
                    enemy.take_damage(1)
                    bullet.kill()
                    break

        # Balas de los enemigos hacia el jugador
        if self.player is not None and self.player.lives > 0:
            player_rect = self.player.get_rect()
            for bullet in self.bullets:
                if not bullet.is_alive or bullet.from_player:
                    continue

                if player_rect.colliderect(bullet.get_rect()):
                    self.player.take_damage(1)
                    bullet.kill() 
                    break            

            # Si el jugador se choca con un enemigo
            for enemy in self.enemies:
                if not enemy.is_alive:
                    continue

                if player_rect.colliderect(enemy.get_rect()):
                    self.player.take_damage(1)
                    break


    def update(self) -> None:
        if self.player is not None:
            self.player.update()
            self.bullets.extend(self.player.act())

        for enemy in self.enemies:
            self.bullets.extend(enemy.act())

        for bullet in self.bullets:
            bullet.update()

        self._check_collisions()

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
        self.boss = None
