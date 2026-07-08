"""Scene base class and the SceneManager that drives the game loop."""

import pygame
from . import theme as T


class Scene:
    """Base class for every screen in the game.

    Subclasses override :meth:`handle_event`, :meth:`update` and :meth:`draw`.
    ``self.manager`` gives access to scene switching and shared game state.
    """

    def __init__(self, manager):
        self.manager = manager
        self.game = manager.game
        self.state = manager.game.state

    # -- lifecycle -------------------------------------------------------
    def on_enter(self):
        pass

    def on_exit(self):
        pass

    # -- per-frame -------------------------------------------------------
    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.fill(T.PAPER)

    # -- convenience -----------------------------------------------------
    def go(self, scene):
        self.manager.switch(scene)


class SceneManager:
    def __init__(self, game):
        self.game = game
        self.current = None
        self._transition = 0.0   # 0..1 fade progress
        self._pending = None
        self._fade_dir = 0       # 1 fading out, -1 fading in

    def switch(self, scene, fade=True):
        if fade:
            self._pending = scene
            self._fade_dir = 1
        else:
            self._set(scene)

    def _set(self, scene):
        if self.current:
            self.current.on_exit()
        self.current = scene
        self.current.on_enter()

    def handle_event(self, event):
        if self._fade_dir != 0:
            return  # ignore input mid-transition
        if self.current:
            self.current.handle_event(event)

    def update(self, dt):
        # handle fade transitions
        if self._fade_dir == 1:
            self._transition = min(1.0, self._transition + dt * 3.2)
            if self._transition >= 1.0:
                self._set(self._pending)
                self._pending = None
                self._fade_dir = -1
        elif self._fade_dir == -1:
            self._transition = max(0.0, self._transition - dt * 3.2)
            if self._transition <= 0.0:
                self._fade_dir = 0
        if self.current:
            self.current.update(dt)

    def draw(self, surf):
        if self.current:
            self.current.draw(surf)
        if self._transition > 0:
            veil = pygame.Surface(surf.get_size())
            veil.fill(T.INK)
            veil.set_alpha(int(self._transition * 255))
            surf.blit(veil, (0, 0))
