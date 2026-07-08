"""Headless test for Case 3 (Scurvy) — updated for rewritten scene flow.

Flow: StoryScene → _design_scene (DecisionScene) → LindTrialScene
      (captain interrupt at Day 3) → RankScene → _conclude_scene
      (DecisionScene) → debrief StoryScene → CaseResultScene
"""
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
    for _ in range(300):
        game.manager.update(0.016)
        if game.manager._fade_dir == 0:
            break
    return game.manager.current


from epi_detective.cases import scurvy  # noqa: E402
from epi_detective.cases.scurvy import _card_rect, CITRUS_INDEX  # noqa: E402

brief = scurvy.build(game.manager)
game.manager._set(brief)
brief.on_done()
design = settle()
render(design, "30_scurvy_design.png")
assert type(design).__name__ == "DecisionScene", type(design).__name__

# pick correct trial design
click(design, design._buttons[0][0].center)
design.cont_btn.on_click()
trial = settle()
render(trial, "31_scurvy_day0.png")
assert type(trial).__name__ == "LindTrialScene", type(trial).__name__

# advance to Day 3 — captain interrupt fires here
for _ in range(3):
    trial._advance()
for _ in range(60):
    trial.update(0.016)
assert trial.captain_phase == "prompt", trial.captain_phase
render(trial, "32_scurvy_captain.png", frames=10)

# hold the protocol (correct choice — keeps trial intact)
trial._hold_protocol()
render(trial, "32b_scurvy_captain_held.png", frames=10)
trial._resume()

# advance Days 4, 5, 6
for _ in range(3):
    trial._advance()
for _ in range(60):
    trial.update(0.016)
render(trial, "33_scurvy_day6.png", frames=90)
assert trial.done_btn.enabled, "done_btn should be enabled after Day 6"

# finish trial → RankScene
trial._finish()
rank = settle()
render(rank, "34_scurvy_rank.png")
assert type(rank).__name__ == "RankScene", type(rank).__name__

# rank all six remedies — citrus first for 3 stars, seawater last
for i in [CITRUS_INDEX, 0, 2, 5, 1, 3]:
    click(rank, _card_rect(i).center)
assert rank.reveal_btn.enabled

rank._reveal()
for _ in range(120):
    rank.update(0.016)
render(rank, "35_scurvy_revealed.png", frames=10)
assert rank.continue_btn.enabled

# proceed to conclude decision
rank._continue()
conclude = settle()
render(conclude, "36_scurvy_conclude.png")
assert type(conclude).__name__ == "DecisionScene", type(conclude).__name__

# pick the correct answer (why comparison mattered)
click(conclude, conclude._buttons[0][0].center)
conclude.cont_btn.on_click()
debrief = settle()
debrief._skip()
result = settle()
render(result, "37_scurvy_result.png", frames=120)
assert type(result).__name__ == "CaseResultScene", type(result).__name__
print("SCURVY OK, result:", type(result).__name__)
pygame.quit()
