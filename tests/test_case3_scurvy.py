"""Headless test for Case 3 (Scurvy)."""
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


from epi_detective.cases import scurvy  # noqa: E402
brief = scurvy.build(game.manager)
game.manager._set(brief)
brief.on_done()
design = settle()
render(design, "30_scurvy_design.png")
assert type(design).__name__ == "DecisionScene"
# pick correct design
click(design, design._buttons[0][0].center)
design._finish()
trial = settle()
render(trial, "31_scurvy_day0.png")
# advance all days
for d in range(6):
    trial._advance()
    for _ in range(60):
        trial.update(0.016)
render(trial, "32_scurvy_day6.png", frames=90)
assert trial.done_btn.enabled
trial._finish()
conclude = settle()
render(conclude, "33_scurvy_conclude.png")
click(conclude, conclude._buttons[0][0].center)
conclude._finish()
debrief = settle()
debrief._skip()
result = settle()
render(result, "34_scurvy_result.png", frames=120)
print("SCURVY OK, result:", type(result).__name__)
pygame.quit()
