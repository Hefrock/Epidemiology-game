"""The top-level Game object: window, clock and main loop."""

import pygame
from . import theme as T
from .scene import SceneManager
from .state import GameState


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(
            "Outbreak! — The Epidemiology Detective")
        self.screen = pygame.display.set_mode((T.WIDTH, T.HEIGHT))
        self.clock = pygame.time.Clock()
        self.state = GameState()
        self.manager = SceneManager(self)
        self.running = True

    def start(self, first_scene_factory):
        """``first_scene_factory`` is called with the manager to build scene 1."""
        self.manager.switch(first_scene_factory(self.manager), fade=False)
        self._loop()

    def _loop(self):
        while self.running:
            dt = self.clock.tick(T.FPS) / 1000.0
            dt = min(dt, 0.05)  # clamp to avoid huge steps after a stall
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif (event.type == pygame.KEYDOWN
                      and event.key == pygame.K_ESCAPE):
                    # Esc backs out to the menu if the scene allows it.
                    if getattr(self.manager.current, "allow_escape", False):
                        self.manager.current.on_escape()
                    else:
                        self.running = False
                else:
                    self.manager.handle_event(event)
            self.manager.update(dt)
            self.manager.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
