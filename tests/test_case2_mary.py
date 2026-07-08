"""Headless test for Case 2 (Mary) and Case 3 (Scurvy)."""
import os
import sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402
from epi_detective.engine.game import Game  # noqa: E402

SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(SHOT, exist_ok=True)
game = Game()


def click(scene, pos):
    scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos,
                                          button=1))


def render(scene, name, frames=2):
    for _ in range(frames):
        scene.update(0.016)
    scene.draw(game.screen)
    pygame.image.save(game.screen, os.path.join(SHOT, name))
    print("  saved", name)


def settle():
    for _ in range(200):
        game.manager.update(0.016)
        if game.manager._fade_dir == 0:
            break
    return game.manager.current


# ---- MARY ----
from epi_detective.cases import mary  # noqa: E402
brief = mary.build(game.manager)
game.manager._set(brief)
brief.on_done()
trace = settle()
render(trace, "20_mary_sickonly.png")
# toggle to everyone
trace._toggle()
render(trace, "21_mary_everyone.png")
# click Mary's row (row 0) and accuse
y = mary.TBL_Y + mary.HEAD_H + 0 * mary.ROW_H + 5
click(trace, (mary.TBL_X + 40, y))
assert trace.selected == 0, f"expected Mary selected, got {trace.selected}"
render(trace, "22_mary_selected.png")
trace._accuse()
explain = settle()
render(explain, "23_mary_explain.png")
assert type(explain).__name__ == "DecisionScene"
# solve explain -> ethics -> debrief -> result
click(explain, explain._buttons[0][0].center)
explain._finish()
ethics = settle()
render(ethics, "24_mary_ethics.png")
click(ethics, ethics._buttons[0][0].center)
ethics._finish()
debrief = settle()
debrief._skip()
result = settle()
render(result, "25_mary_result.png", frames=120)
print("MARY OK, result:", type(result).__name__)
pygame.quit()
