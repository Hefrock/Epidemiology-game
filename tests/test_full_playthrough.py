"""Full integration test: real Game loop boots + full 3-case playthrough."""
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
    # click the correct option, then continue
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
cur = settle()                        # cholera done, next -> mary briefing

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
cur = skip_story(cur)                 # -> design decision
cur = solve_decision(cur)             # -> trial
for _ in range(6):
    cur._advance()
cur._finish()
cur = settle()                        # conclude decision
cur = solve_decision(cur)             # -> debrief
cur = skip_story(cur)                 # -> result
assert type(cur).__name__ == "CaseResultScene", type(cur).__name__
assert game.state.completed.get("scurvy") == 3, game.state.completed
assert cur.next_btn.enabled is False  # no next case
assert game.state.total_stars() == 9

print("FULL PLAYTHROUGH OK — all 3 cases solved, 9/9 stars, no crashes.")
pygame.quit()
