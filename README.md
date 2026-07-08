# Outbreak! — The Epidemiology Detective

An educational detective game for **tweens and teens** that teaches the
fundamentals of epidemiology through three landmark historical investigations.
Built with **Python + pygame**.

The core design principle: **failure teaches you something new.** Wrong guesses
never end the game — instead they reveal the *actual* epidemiological lesson
behind the mistake (why "bad air" is wrong, why only looking at the sick hides
a carrier, why an uncontrolled trial proves nothing), then invite the player to
re-investigate. A 1–3 star "Detective Rating" rewards careful reasoning over
guessing.

---

## The three cases

Each case is a self-contained investigation with a briefing, a hands-on
investigative tool, decision points that teach through failure, and a debrief
connecting the game to real history.

| # | Case | Real event | Skill you learn |
|---|------|-----------|-----------------|
| 1 | **The Broad Street Pump** | John Snow & the 1854 London cholera outbreak | Spot-mapping cases to find a common source |
| 2 | **The Healthy Carrier** | Mary Mallon ("Typhoid Mary"), 1906 | Contact tracing & asymptomatic carriers |
| 3 | **The Sailors' Curse** | James Lind's 1747 scurvy trial | Controlled experiments & confounding |

They build on one another:

* **Cholera** — finding the *source* of an epidemic (mapping).
* **Typhoid Mary** — understanding how disease *spreads between people* (tracing).
* **Scurvy** — discovering how to *prevent* disease through fair experiment.

### How each case teaches through failure

* **Cholera:** You start on a useless *list* of the dead — no pattern visible.
  Switch to *map* view and the deaths cluster around one pump. If you blame
  "bad air" (the popular 1854 theory), the game shows why the map disproves it.
  The brewery (workers drank beer) and workhouse (its own well) are natural
  "control" groups that clinch the waterborne answer.
* **Mary:** A line-list matrix of people × outbreaks. In "only the sick" view,
  every outbreak has different victims and no link appears — a dead end. Switch
  to "everyone present" and one healthy cook appears at *every* outbreak. The
  lesson: a carrier can spread disease while feeling perfectly well. Ends on the
  real ethical tension between public safety and personal liberty.
* **Scurvy:** You first *design* the trial. Treating everyone the same leaves
  nothing to compare; changing diet *and* remedy at once is confounding. The
  fair test — one variable changed, everything else held equal — lets you watch
  six groups and see only the citrus pair recover.

---

## Running the game

Requires Python 3.9+ and pygame.

```bash
pip install -r requirements.txt
python3 main.py
```

### NixOS

On NixOS, don't use `pip` — pip's prebuilt pygame wheel won't run (its ELF
interpreter isn't on the NixOS filesystem). Get pygame from nixpkgs instead,
which is patched to find SDL2 and friends correctly.

```bash
# One-liner, no files needed:
nix-shell -p 'python3.withPackages(ps: [ps.pygame])' --run 'python3 main.py'

# Or, using the committed shell.nix:
nix-shell            # enter the dev shell
python3 main.py

# Or, with flakes:
nix run             # launches the game
nix develop         # or drop into a dev shell, then: python3 main.py
```

This needs a graphical session (X11 or Wayland). On Wayland, SDL should pick the
right backend automatically; if you hit a video-driver error, try
`SDL_VIDEODRIVER=wayland python3 main.py` or `SDL_VIDEODRIVER=x11 …`.

**Controls:** mouse to click; `Space`/`Enter` to advance dialogue; `Esc` backs
out to the menu (or quits from the title).

Progress and stars are saved to `~/.epi_detective_save.json`, so a young player
can stop and come back later. Each case unlocks the next.

---

## Project layout

```
main.py                     Entry point
epi_detective/
  menu.py                   Title screen + case-selection map
  engine/
    theme.py                Colours, fonts, layout constants
    ui.py                   Panels, buttons, wrapped text
    icons.py                Vector icons (stars, checks, buildings…)
    scene.py                Scene base class + SceneManager (with fades)
    screens.py              StoryScene + DecisionScene (the teaching loop)
    state.py                Progress, stars, save/load
    game.py                 Window + main loop
  cases/
    __init__.py             Case dispatch + shared result screen
    cholera.py              Case 1 — interactive spot-map
    mary.py                 Case 2 — contact-tracing matrix
    scurvy.py               Case 3 — controlled trial
tests/                      Headless smoke + full-playthrough tests
```

All graphics are drawn procedurally in pygame (a warm "case-file" aesthetic) —
**no external art assets are required**, so the game runs anywhere pygame does.

---

## Testing

The tests run headless (using SDL's dummy video driver) and both exercise the
game logic and render screenshots to `tests/_shots/` for visual inspection.

```bash
python3 tests/test_full_playthrough.py   # plays all 3 cases end-to-end
python3 tests/test_case1_cholera.py      # per-case flow + screenshots
python3 tests/test_case2_mary.py
python3 tests/test_case3_scurvy.py
```

---

## Extending the game with new cases

The engine is deliberately reusable. A new case is a Python module in
`epi_detective/cases/` that chains `StoryScene` (narrative) and `DecisionScene`
(teach-through-failure) screens, plus any custom investigative scene subclassing
`engine.scene.Scene`. Register it in `engine/state.py` (`CASE_ORDER`,
`CASE_TITLES`) and `cases/__init__.py` (`build_case`), and add its card metadata
in `menu.py`.

Good candidate follow-up cases: a measles/vaccination herd-immunity case, a
foodborne-outbreak line-list ("church picnic" attack-rate case), or a modern
contact-tracing / R-number case.

---

## A note on historical accuracy

The cases use real names, places, and figures, simplified for a young audience.
The debrief screen of each case separates the game from the documented history
(e.g. the real pump-handle removal date, Mary Mallon's ~26 years of isolation,
why British sailors became "limeys"). The intent is to spark curiosity that
sends players to the real stories.
