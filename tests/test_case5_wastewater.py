"""Headless test for Case 5 (Wastewater Surveillance, Omicron Dec 2021).

Flow: StoryScene → WastewatchScene (advance days, issue alert)
      → _why_leading_scene (DecisionScene) → _council_scene (DecisionScene)
      → debrief StoryScene → CaseResultScene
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


from epi_detective.cases import wastewater  # noqa: E402
from epi_detective.cases.wastewater import ALERT_EARLY, ALERT_LATE  # noqa: E402

brief = wastewater.build(game.manager)
game.manager._set(brief)
brief.on_done()
ww = settle()
render(ww, "50_wastewater_day0.png")
assert type(ww).__name__ == "WastewatchScene", type(ww).__name__

# Advance to Day 7 — well inside the optimal alert window (Days 4–12)
for _ in range(7):
    ww._advance()
render(ww, "51_wastewater_day7.png")
assert ww.day == 7
assert ALERT_EARLY <= ww.day <= ALERT_LATE, f"Day {ww.day} outside optimal window"

# Issue the alert
ww._issue_alert()
assert ww.alert_day == 7
assert ww.finish_btn.enabled
render(ww, "52_wastewater_alerted.png")

# Score and move to why-leading decision
ww._finish()
why = settle()
render(why, "53_wastewater_why_leading.png")
assert type(why).__name__ == "DecisionScene", type(why).__name__

# Solve: presymptomatic shedding + untested cases (correct answer)
for r, opt in why._buttons:
    if opt["correct"]:
        click(why, r.center)
        break
why.cont_btn.on_click()
council = settle()
render(council, "54_wastewater_council.png")
assert type(council).__name__ == "DecisionScene", type(council).__name__

# Solve: wastewater gives 7–10 days lead time (correct answer)
for r, opt in council._buttons:
    if opt["correct"]:
        click(council, r.center)
        break
council.cont_btn.on_click()
debrief = settle()
debrief._skip()
result = settle()
render(result, "55_wastewater_result.png", frames=120)
assert type(result).__name__ == "CaseResultScene", type(result).__name__
print("WASTEWATER OK, result:", type(result).__name__)
pygame.quit()
