"""Headless test for Case 4 (The Surat Plague, 1994).

Flow: StoryScene → SourceTriageScene → _plague_type_scene (DecisionScene)
      → _response_scene (DecisionScene) → debrief StoryScene → CaseResultScene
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


from epi_detective.cases import surat  # noqa: E402
from epi_detective.cases.surat import REPORTS  # noqa: E402

brief = surat.build(game.manager)
game.manager._set(brief)
brief.on_done()
triage = settle()
render(triage, "40_surat_triage_start.png")
assert type(triage).__name__ == "SourceTriageScene", type(triage).__name__

# Select each report and classify it correctly
for i, rep in enumerate(REPORTS):
    triage._select(i)
    triage._classify(rep["correct"])
    render(triage, f"40b_surat_classified_{i}.png", frames=1)

render(triage, "41_surat_triage_done.png")
assert triage.proceed_btn.enabled, "proceed button should enable after all 6 classified"
assert len(triage.classified) == len(REPORTS)

# Proceed to plague type decision
triage._proceed()
plague = settle()
render(plague, "42_surat_plague_type.png")
assert type(plague).__name__ == "DecisionScene", type(plague).__name__

# Solve: pneumonic plague (correct answer)
for r, opt in plague._buttons:
    if opt["correct"]:
        click(plague, r.center)
        break
plague.cont_btn.on_click()
response = settle()
render(response, "43_surat_response.png")
assert type(response).__name__ == "DecisionScene", type(response).__name__

# Solve: targeted proportionate response (correct answer)
for r, opt in response._buttons:
    if opt["correct"]:
        click(response, r.center)
        break
response.cont_btn.on_click()
debrief = settle()
debrief._skip()
result = settle()
render(result, "44_surat_result.png", frames=120)
assert type(result).__name__ == "CaseResultScene", type(result).__name__
print("SURAT OK, result:", type(result).__name__)
pygame.quit()
