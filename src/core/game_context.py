import pygame


class GameContext:
    def __init__(
        self,
        screen: pygame.Surface,
    ) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.dt = 0.0
        self.elapsed_time = 0.0

    def start_run(self) -> None:
        """Resetea los contadores al iniciar una partida."""
        self.dt = 0.0
        self.elapsed_time = 0.0
        self.clock.tick(60)

    def resume(self) -> None:
        """Descarta el tiempo transcurrido durante una pausa."""
        self.clock.tick(60)

    def tick(self) -> float:
        """Avanza el reloj a 60 FPS y devuelve dt en segundos."""
        self.dt = min(self.clock.tick(60) / 1000.0, 0.05)
        return self.dt

    def advance_game_time(self) -> None:
        """Solo se llama cuando la partida está activa."""
        self.elapsed_time += self.dt

    def set_screen(self, screen: pygame.Surface) -> None:
        self.screen = screen
