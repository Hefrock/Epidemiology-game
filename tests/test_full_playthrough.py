"""Full integration test: real Game loop boots + all 5-case playthrough."""
import os
import sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402
from epi_detective.engine.game import Game  # noqa: E402
from epi_detective.menu import TitleScene  # noqa: E402

game = Game()
# fresh progress
game.state.completed = {}


def click(pos):
    game.manager.handle_event(pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, pos=pos, button=1))


def settle():
    for _ in range(300):
        game.manager.update(0.05)
        if game.manager._fade_dir == 0:
            break
    return game.manager.current


def solve_decision(dec):
    for r, opt in dec._buttons:
        if opt["correct"]:
            click(r.center)
            break
    dec.cont_btn.on_click()
    return settle()


def skip_story(s):
    s._skip()
    return settle()


game.manager._set(TitleScene(game.manager))
cur = settle()
assert type(cur).__name__ == "TitleScene"

# open case files
cur.play_btn.on_click()
cur = settle()
assert type(cur).__name__ == "CaseSelectScene", type(cur).__name__

# ---- CASE 1: cholera ----
cur._open("cholera")
cur = settle()                        # cholera briefing StoryScene
cur = skip_story(cur)                 # -> map
cur._toggle()                         # map view
click((360, 360))                     # broad st pump
cur._finish()
cur = settle()                        # decision: name source
cur = solve_decision(cur)             # -> action decision
cur = solve_decision(cur)             # -> debrief story
cur = skip_story(cur)                 # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("cholera") == 3, game.state.completed
cur.next_btn.on_click()
cur = settle()                        # -> mary briefing

# ---- CASE 2: mary ----
import epi_detective.cases.mary as M   # noqa: E402
cur = skip_story(cur)                 # -> trace
cur._toggle()                         # everyone view
y = M.TBL_Y + M.HEAD_H + 0 * M.ROW_H + 5
click((M.TBL_X + 40, y))              # select Mary
cur._accuse()
cur = settle()                        # explain decision
cur = solve_decision(cur)             # -> ethics
cur = solve_decision(cur)             # -> debrief
cur = skip_story(cur)                 # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("mary") == 3, game.state.completed
cur.next_btn.on_click()
cur = settle()                        # -> scurvy briefing

# ---- CASE 3: scurvy ----
from epi_detective.cases.scurvy import _card_rect, CITRUS_INDEX  # noqa: E402

cur = skip_story(cur)                 # -> design decision
cur = solve_decision(cur)             # -> LindTrialScene

# advance to Day 3 — captain interrupt fires
for _ in range(3):
    cur._advance()
assert cur.captain_phase == "prompt"
cur._hold_protocol()                  # hold the trial (correct choice)
cur._resume()

# advance Days 4, 5, 6
for _ in range(3):
    cur._advance()
assert cur.done_btn.enabled

# finish trial -> RankScene
cur._finish()
cur = settle()
assert type(cur).__name__ == "RankScene"

# rank all six remedies — citrus first for 3 stars
for i in [CITRUS_INDEX, 0, 2, 5, 1, 3]:
    cur.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                        pos=_card_rect(i).center, button=1))
cur._reveal()
for _ in range(120):
    cur.update(0.016)
assert cur.continue_btn.enabled

cur._continue()
cur = settle()                        # -> conclude decision
cur = solve_decision(cur)            # -> debrief
cur = skip_story(cur)                # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("scurvy") == 3, game.state.completed
cur.next_btn.on_click()
cur = settle()                        # -> surat briefing

# ---- CASE 4: surat ----
from epi_detective.cases.surat import REPORTS  # noqa: E402

cur = skip_story(cur)                 # -> SourceTriageScene
assert type(cur).__name__ == "SourceTriageScene"

# classify all reports correctly
for i, rep in enumerate(REPORTS):
    cur._select(i)
    cur._classify(rep["correct"])
assert cur.proceed_btn.enabled

cur._proceed()
cur = settle()                        # -> plague type decision
cur = solve_decision(cur)            # -> response decision
cur = solve_decision(cur)            # -> debrief
cur = skip_story(cur)                # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("surat") is not None, game.state.completed
cur.next_btn.on_click()
cur = settle()                        # -> wastewater briefing

# ---- CASE 5: wastewater ----
from epi_detective.cases.wastewater import ALERT_EARLY, ALERT_LATE  # noqa: E402

cur = skip_story(cur)                 # -> WastewatchScene
assert type(cur).__name__ == "WastewatchScene"

# advance to Day 7 — inside the optimal alert window
for _ in range(7):
    cur._advance()
assert ALERT_EARLY <= cur.day <= ALERT_LATE

cur._issue_alert()
cur._finish()
cur = settle()                        # -> why-leading decision
cur = solve_decision(cur)            # -> council decision
cur = solve_decision(cur)            # -> debrief
cur = skip_story(cur)                # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("wastewater") is not None, game.state.completed
assert cur.next_btn.enabled is False, "No case after wastewater"
assert game.state.total_stars() == 15, f"Expected 15 stars, got {game.state.total_stars()}"

print("FULL PLAYTHROUGH OK — all 5 cases solved, 15/15 stars, no crashes.")
pygame.quit()
