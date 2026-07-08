"""Regression test for the StoryScene end-of-pages IndexError.

Finishing the last narrative page starts a scene-switch fade, during which the
real game loop keeps DRAWING the old StoryScene. Previously the page index had
been advanced past the end, so drawing raised IndexError. This test mimics the
real loop (update + draw every frame) across the whole fade.
"""
import os
import sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402
from epi_detective.engine.game import Game  # noqa: E402
from epi_detective.cases import cholera  # noqa: E402

game = Game()


def pump_frame():
    """One real-loop frame: update then draw, exactly like Game._loop."""
    game.manager.update(0.016)
    game.manager.draw(game.screen)


# Start on the cholera briefing (a StoryScene with several pages).
brief = cholera.build(game.manager)
game.manager._set(brief)

# Click "Continue"/"Begin" through every page, drawing frames in between —
# including the click on the final page that triggers the fade.
for _ in range(len(brief.pages) + 1):
    # reveal full text, then advance
    brief._advance()   # finish typewriter
    brief._advance()   # go to next page (or finish on the last)
    for _ in range(6):
        pump_frame()

# Keep pumping frames until the fade fully resolves to the next scene.
for _ in range(200):
    pump_frame()
    if game.manager._fade_dir == 0:
        break

nxt = type(game.manager.current).__name__
assert nxt == "CholeraMapScene", f"expected map scene, got {nxt}"
print("REGRESSION OK — no IndexError drawing StoryScene through the fade;",
      "advanced to", nxt)
pygame.quit()
