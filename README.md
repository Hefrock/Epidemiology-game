# Outbreak! — The Epidemiology Detective

An educational detective game for **tweens and teens** that teaches the
fundamentals of epidemiology through five landmark investigations — three
historical, two modern. Built with **Python + pygame**.

The core design principle: **failure teaches you something new.** Wrong guesses
never end the game — instead they reveal the *actual* epidemiological lesson
behind the mistake, then invite the player to re-investigate. A 1–3 star
"Detective Rating" rewards careful reasoning over guessing.

---

## The five cases

Each case is a self-contained investigation with a briefing, a hands-on
investigative tool, decision points that teach through failure, and a debrief
connecting the game to real history.

| # | Case | Real event | Skill you learn |
|---|------|-----------|-----------------|
| 1 | **The Broad Street Pump** | John Snow & the 1854 London cholera outbreak | Spot-mapping cases to find a common source |
| 2 | **The Healthy Carrier** | Mary Mallon ("Typhoid Mary"), 1906 | Contact tracing & asymptomatic carriers |
| 3 | **The Sailors' Curse** | James Lind's 1747 scurvy trial at sea | Controlled experiments & confounding |
| 4 | **The Surat Plague** | India's 1994 pneumonic plague panic | Information epidemiology & the infodemic |
| 5 | **The Sewage Signal** | Omicron wastewater surveillance, Dec 2021 | Leading vs. lagging indicators |

Each case unlocks the next. They build a detective's full toolkit:

* **Cholera** — finding the *source* (mapping).
* **Typhoid Mary** — how disease *spreads between people* (contact tracing).
* **Scurvy** — how to *prove causation* through a fair experiment.
* **Surat** — how to *distinguish signal from noise* when reports conflict.
* **Wastewater** — how to *act before certainty* on an early warning signal.

### How each case teaches through failure

* **Cholera:** You start on a useless *list* of the dead — no pattern visible.
  Switch to *map* view and the deaths cluster around one pump. If you blame
  "bad air" (the popular 1854 theory), the game shows why the map disproves it.
  The brewery and workhouse are natural control groups that clinch the waterborne
  answer.

* **Typhoid Mary:** A line-list matrix of people × outbreaks. In "only the sick"
  view, every outbreak has different victims and no link appears — a dead end.
  Switch to "everyone present" and one healthy cook appears at *every* outbreak.
  Ends on the real ethical tension between public safety and personal liberty.

* **Scurvy:** Six pairs of sailors, six different remedies, one controlled trial.
  Health percentages are hidden — you observe the sailors, not the numbers. A
  captain's interrupt at Day 3 raises the ethics of continuing an experiment while
  men are dying. You rank all six remedies before the reveal, then answer: *why
  did the comparison matter?*

* **Surat Plague:** Six conflicting dispatches land on your desk — a WHO field
  cable, hospital records, a newspaper headline, an anonymous caller, a railway
  medical officer's report, a municipal sanitation log. Classify each as confirmed
  data, needs verification, or rumour before you can calibrate the response.
  52 people died. 300,000 fled.

* **Wastewater:** A dual-chart dashboard shows SARS-CoV-2 RNA in city sewage and
  confirmed clinical cases advancing day by day. Wastewater rises first — by
  roughly 9 days. You choose when the signal is strong enough to justify a public
  alert, weighing early warning against the cry-wolf problem. Too early: noise.
  Too late: hospitals already filling.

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
can stop and come back later.

---

## Project layout

```
main.py                     Entry point
epi_detective/
  menu.py                   Title screen + case-selection map (auto-scales 1–5 cards)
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
    scurvy.py               Case 3 — controlled trial with captain interrupt
    surat.py                Case 4 — source triage (confirmed / verify / rumour)
    wastewater.py           Case 5 — dual-chart wastewater dashboard
tests/                      Headless smoke + playthrough tests
```

All graphics are drawn procedurally in pygame (a warm "case-file" aesthetic) —
**no external art assets are required**, so the game runs anywhere pygame does.

---

## Testing

The tests run headless (using SDL's dummy video driver) and both exercise the
game logic and render screenshots to `tests/_shots/` for visual inspection.

```bash
python3 tests/test_full_playthrough.py   # plays all cases end-to-end
python3 tests/test_case1_cholera.py
python3 tests/test_case2_mary.py
python3 tests/test_case3_scurvy.py
```

---

## Extending the game

The engine is deliberately reusable. A new case is a Python module in
`epi_detective/cases/` that chains `StoryScene` (narrative) and `DecisionScene`
(teach-through-failure) screens, plus any custom investigative scene subclassing
`engine.scene.Scene`. Register it in `engine/state.py` (`CASE_ORDER`,
`CASE_TITLES`) and `cases/__init__.py` (`build_case`), and add its card metadata
in `menu.py`.

---

## A note on historical accuracy

The cases use real names, places, and figures, simplified for a young audience.
The debrief screen of each case separates the game from the documented history
(e.g. the real pump-handle removal date, Mary Mallon's ~26 years of isolation,
the WHO's confirmed 52 deaths in Surat vs. the newspaper's thousands, the CDC
NWSS's 4,000+ wastewater monitoring sites). The intent is to spark curiosity
that sends players to the real stories.

---

## License

Source code: [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0)

Educational content (case narratives, historical scenarios, in-game text):
[Creative Commons Attribution-NonCommercial 4.0](LICENSE) (CC BY-NC 4.0)

Copyright © 2026 Jon Heflin. For institutional or commercial licensing:
dr.jonheflin@gmail.com
