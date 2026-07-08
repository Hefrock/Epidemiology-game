"""Headless smoke test: build each scene, render it, save a PNG, exercise logic.

Runs with the SDL 'dummy' driver so it needs no display. Verifies the game
imports, scenes render without crashing, and key interactions advance state.
"""
import os
import sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402
from epi_detective.engine import theme as T  # noqa: E402
from epi_detective.engine.game import Game  # noqa: E402
from epi_detective.menu import TitleScene, CaseSelectScene  # noqa: E402

SHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(SHOT_DIR, exist_ok=True)


def click(scene, pos, button=1):
    ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button)
    scene.handle_event(ev)


def move(scene, pos):
    ev = pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0),
                            buttons=(0, 0, 0))
    scene.handle_event(ev)


def render(scene, name, frames=2):
    for _ in range(frames):
        scene.update(0.016)
    scene.draw(game.screen)
    pygame.image.save(game.screen, os.path.join(SHOT_DIR, name))
    print("  saved", name)


def settle():
    """Pump manager updates until any fade transition completes."""
    for _ in range(200):
        game.manager.update(0.016)
        if game.manager._fade_dir == 0:
            break
    return game.manager.current


# unlock all cases for testing
game = Game()
game.state.completed = {"cholera": 0, "mary": 0}

# --- title ---
title = TitleScene(game.manager)
game.manager._set(title)
render(title, "01_title.png")

# --- case select ---
sel = CaseSelectScene(game.manager)
game.manager._set(sel)
render(sel, "02_caseselect.png")

# --- cholera briefing ---
from epi_detective.cases import cholera  # noqa: E402
brief = cholera.build(game.manager)
game.manager._set(brief)
render(brief, "03_cholera_brief.png", frames=200)  # let typewriter finish

# advance to map
brief.on_done()
map_scene = settle()
render(map_scene, "04_cholera_list.png")

# toggle to map view
map_scene._toggle()
render(map_scene, "05_cholera_map.png")

# click the Broad Street pump (source) and buildings
click(map_scene, (360, 360))
click(map_scene, (415, 320))
click(map_scene, (300, 250))
render(map_scene, "06_cholera_investigated.png")
assert map_scene.source_found, "source should be found"
assert len(map_scene.buildings_found) == 2, "both buildings should be found"

# go to decision
map_scene._finish()
dec = settle()
render(dec, "07_cholera_decision.png")

# pick a WRONG answer first (miasma) to test failure-teaches
click(dec, (dec._buttons[0][0].center))
render(dec, "08_cholera_wrong.png")
assert game.manager.current is dec, "wrong answer should not advance"

# now pick correct
click(dec, (dec._buttons[1][0].center))
assert dec.solved, "correct answer should solve"
render(dec, "09_cholera_correct.png")

# advance through action -> debrief -> result
dec._finish()
action = settle()
click(action, action._buttons[0][0].center)  # correct action
action._finish()
debrief = settle()
# skip debrief pages
debrief._skip()
result = settle()
render(result, "10_cholera_result.png", frames=120)  # let stars animate
print("Result scene type:", type(result).__name__)

print("SMOKE TEST PASSED")
pygame.quit()
