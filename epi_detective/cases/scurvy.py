"""Case 3 — The Sailors' Curse (James Lind's 1747 scurvy trial).

Teaching goals:
* Designing a fair test: hold everything the same (diet, quarters, daily
  routine) and change only ONE thing — the remedy — with several groups to
  COMPARE. This is the controlled experiment.
* The failure-teaches twists live in the design choices: treating everyone the
  same gives nothing to compare against; changing many things at once
  (confounding) means you can't tell what worked.
* Running the trial, only the citrus pair recovers — and because every group
  had the same rest and food, you know it was the fruit, not luck.
"""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

# Six remedies Lind actually tested, with the health each pair reaches per day.
# Values are 0..100. All pairs start gravely ill at 18.
REMEDIES = [
    ("Cider", [18, 22, 27, 31, 34, 36, 38]),
    ("Elixir of vitriol", [18, 19, 20, 21, 21, 22, 22]),
    ("Vinegar", [18, 20, 21, 22, 23, 24, 24]),
    ("Seawater", [18, 17, 16, 14, 13, 12, 11]),
    ("Oranges & lemons", [18, 30, 48, 66, 82, 92, 98]),
    ("Barley & nutmeg", [18, 20, 22, 23, 24, 25, 26]),
]
CITRUS_INDEX = 4
MAX_DAY = 6


def _status(v):
    if v >= 80:
        return "Fit for duty!", T.GREEN
    if v >= 45:
        return "Recovering", (150, 170, 70)
    if v >= 30:
        return "Slightly better", T.GOLD
    if v >= 16:
        return "Gravely ill", T.CRIMSON
    return "Worsening", (120, 40, 40)


class LindTrialScene(Scene):
    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.day = 0
        self.anim = 0.0            # eased progress toward self.day
        self.next_btn = ui.Button((T.WIDTH // 2 - 320, T.HEIGHT - 78, 300, 54),
                                   "Advance one day  »", self._advance,
                                   color=T.BLUE)
        self.done_btn = ui.Button((T.WIDTH // 2 + 20, T.HEIGHT - 78, 300, 54),
                                   "Read the results  »", self._finish,
                                   color=T.GREEN, enabled=False)
        self.back_btn = ui.Button((40, T.HEIGHT - 66, 120, 42), "« Menu",
                                   self._menu, color=T.PAPER_DARK,
                                   text_color=T.INK_SOFT, size=18)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _advance(self):
        if self.day < MAX_DAY:
            self.day += 1
        if self.day >= MAX_DAY:
            self.done_btn.enabled = True
            self.next_btn.enabled = False

    def _finish(self):
        self.go(_conclude_scene(self.manager, self.attempts))

    def handle_event(self, event):
        self.next_btn.handle(event)
        self.done_btn.handle(event)
        self.back_btn.handle(event)

    def update(self, dt):
        self.anim += (self.day - self.anim) * min(1.0, dt * 4)

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("The Ship's Trial — HMS Salisbury", 28, T.INK,
                  "serif", bold=True), (60, 60))
        surf.blit(ui.render_text(
            "Same food, same quarters, same rest for all — only the remedy "
            "differs. Watch and compare.", 18, T.INK_SOFT, italic=True),
            (62, 100))
        surf.blit(ui.render_text(f"Day {self.day} of {MAX_DAY}", 24,
                  T.BLUE, bold=True), (T.WIDTH - 220, 66))

        cols, cw, ch, gap = 3, 320, 176, 20
        x0 = (T.WIDTH - (cols * cw + (cols - 1) * gap)) // 2
        y0 = 150
        for i, (name, series) in enumerate(REMEDIES):
            r = pygame.Rect(x0 + (i % cols) * (cw + gap),
                            y0 + (i // cols) * (ch + gap), cw, ch)
            self._draw_pair(surf, r, name, series, i == CITRUS_INDEX)

        self.next_btn.draw(surf)
        self.done_btn.draw(surf)
        self.back_btn.draw(surf)

    def _draw_pair(self, surf, r, name, series, is_citrus):
        # interpolate health along the animated day
        lo = int(self.anim)
        frac = self.anim - lo
        hi = min(lo + 1, MAX_DAY)
        val = series[lo] + (series[hi] - series[lo]) * frac
        label, col = _status(val)

        highlight = is_citrus and self.day >= MAX_DAY and val >= 80
        ui.draw_panel(surf, r, color=T.PANEL,
                      line=T.GREEN if highlight else T.PANEL_LINE,
                      radius=12)
        surf.blit(ui.render_text(name, 20, T.INK, bold=True),
                  (r.x + 16, r.y + 12))
        surf.blit(ui.render_text("Remedy given twice daily", 13, T.INK_SOFT,
                  italic=True), (r.x + 16, r.y + 38))

        # two sailor figures whose colour reflects health
        for s in range(2):
            _draw_sailor(surf, (r.x + 44 + s * 60, r.y + 96), val)

        # health bar
        bar = pygame.Rect(r.x + 150, r.y + 74, 150, 20)
        pygame.draw.rect(surf, (218, 210, 194), bar, border_radius=8)
        fill = bar.copy()
        fill.w = int(bar.w * val / 100)
        pygame.draw.rect(surf, col, fill, border_radius=8)
        pygame.draw.rect(surf, T.INK_SOFT, bar, 1, border_radius=8)
        surf.blit(ui.render_text(f"Health {int(val)}%", 15, T.INK),
                  (r.x + 150, r.y + 100))
        surf.blit(ui.render_text(label, 17, col, bold=True),
                  (r.x + 150, r.y + 124))
        if highlight:
            from ..engine import icons
            icons.draw_star(surf, (r.x + 24, r.bottom - 18), 9, color=T.GREEN)
            surf.blit(ui.render_text("recovered", 15, T.GREEN, bold=True),
                      (r.x + 38, r.bottom - 26))


def _draw_sailor(surf, center, health):
    """A little sailor; pale/greenish when ill, ruddy when well."""
    cx, cy = center
    t = max(0.0, min(1.0, (health - 15) / 80))
    skin = (int(150 + 70 * t), int(160 + 20 * t), int(140 * (1 - t) + 120 * t))
    pygame.draw.circle(surf, skin, (cx, cy - 14), 9)          # head
    pygame.draw.rect(surf, T.BLUE, (cx - 9, cy - 6, 18, 22),  # jacket
                     border_radius=4)
    if health < 30:
        # slumped: a small frown mark
        pygame.draw.line(surf, (90, 40, 40), (cx - 4, cy - 11),
                         (cx + 4, cy - 11), 2)


# ---------------------------------------------------------------------------
def _conclude_scene(manager, attempts):
    options = [
        {"text": "Oranges and lemons — the citrus pair recovered fully",
         "correct": True,
         "feedback": "Exactly. Only the citrus pair became fit for duty. And "
         "because every group ate the same food, slept in the same quarters "
         "and rested the same, the ONLY thing that could explain their "
         "recovery is the fruit. That is the power of a controlled "
         "comparison."},
        {"text": "They simply recovered on their own — it was rest, not any "
                 "remedy",
         "correct": False,
         "feedback": "Clever thought — but every pair got the SAME rest, food "
         "and quarters, and only the citrus pair recovered. If rest alone "
         "were the cure, they would ALL have improved equally. The comparison "
         "groups are exactly what rules 'rest' out."},
        {"text": "Cider — its group improved a little, so it must be the cure",
         "correct": False,
         "feedback": "The cider pair improved slightly, which is worth noting, "
         "but they never became fit for duty. When you COMPARE the groups, the "
         "citrus recovery is dramatic and complete while cider is weak. Always "
         "compare the size of the effect, not just any change."},
    ]
    return DecisionScene(
        manager,
        title="Read the Evidence",
        prompt="After six days, only one pair is fit for duty. Which remedy "
               "cured the scurvy?",
        subtitle="Use the comparison between groups to defend your answer.",
        options=options,
        accent=T.BLUE,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts)),
    )


def _debrief(manager, attempts):
    pages = [
        {"speaker": "The Result",
         "text": "The two sailors given oranges and lemons were nearly fit "
                 "for duty in under a week, while every other pair stayed "
                 "ill. By keeping everything else identical, you proved that "
                 "citrus fruit — not rest, not luck, not sea air — cures "
                 "scurvy.",
         "label": "Case 3 — The Sailors' Curse"},
        {"speaker": "Why it mattered",
         "text": "This was one of the first CONTROLLED experiments in "
                 "medical history. Its secret is fairness: change just one "
                 "thing at a time and compare against groups that didn't get "
                 "it. The same logic tests every medicine and vaccine we use "
                 "today.",
         "label": "The controlled trial"},
        {"speaker": "Your detective toolkit",
         "text": "• A fair test changes ONE thing and keeps the rest the "
                 "same.\n"
                 "• Comparison (control) groups rule out luck and 'it got "
                 "better on its own'.\n"
                 "• Changing many things at once (confounding) hides the real "
                 "cause."},
    ]
    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "A controlled experiment changes one variable and holds the rest fixed.",
        "Comparison groups rule out luck and natural recovery.",
        "Citrus (vitamin C) prevents and cures scurvy.",
    ]
    real = ("James Lind ran this trial aboard HMS Salisbury in 1747. Decades "
            "later the Royal Navy issued lemon and lime juice to sailors — "
            "which is why British sailors were nicknamed 'limeys'. The cure "
            "was vitamin C, not identified until the 1930s.")
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "scurvy", stars, takeaways, real)),
        title="Case Debrief", accent=T.BLUE)


def _design_scene(manager, attempts):
    """The core methodology lesson, before running the trial."""
    options = [
        {"text": "Split them into 6 pairs, give each pair a DIFFERENT remedy, "
                 "and keep their food, quarters and rest identical",
         "correct": True,
         "feedback": "This is a fair test. Because everything except the "
         "remedy is the same, any difference in recovery must be caused by "
         "the remedy itself — and the six groups let you COMPARE them side "
         "by side. Let's run it."},
        {"text": "Give all twelve sailors the same citrus fruit, since you "
                 "already suspect it works",
         "correct": False,
         "feedback": "If everyone gets the same thing and improves, how would "
         "you know it was the fruit and not simply rest or time? Without a "
         "COMPARISON group getting something different, you can't prove the "
         "cause. A fair test needs groups to compare."},
        {"text": "Give each pair a different remedy AND feed each pair a "
                 "different diet to keep it interesting",
         "correct": False,
         "feedback": "Now you've changed TWO things at once — remedy and "
         "diet. If a pair recovers, was it the remedy or the diet? This is "
         "called confounding: mixing variables so you can't tell which one "
         "mattered. Change only ONE thing at a time."},
    ]
    return DecisionScene(
        manager,
        title="Design a Fair Test",
        prompt="You have twelve sailors, all equally sick with scurvy, and "
               "six possible remedies. How should you set up your experiment "
               "to discover which remedy actually works?",
        subtitle="This choice is the whole science. Make it a FAIR test.",
        options=options,
        accent=T.BLUE,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(LindTrialScene(manager, attempts)),
    )


# ---------------------------------------------------------------------------
def build(manager):
    attempts = {"wrong": 0}
    pages = [
        {"speaker": "Dispatch",
         "text": "The open sea, 1747. Two months from land aboard HMS "
                 "Salisbury, the crew is dying of scurvy. Gums rot and bleed, "
                 "old wounds tear open, teeth fall out, and men grow too weak "
                 "to stand. On long voyages, scurvy kills more sailors than "
                 "storms and battles combined.",
         "label": "Case 3 — The Sailors' Curse"},
        {"speaker": "The confusion",
         "text": "Everyone has a favourite cure — sea water, vinegar, cider, "
                 "even sulphuric acid — and no way to tell whose is right. "
                 "Sailors try a remedy, some get better, some don't, and no "
                 "one learns anything. You are ship's surgeon James Lind, and "
                 "you refuse to just guess.",
         "label": "Six remedies, no proof"},
        {"speaker": "Your mission",
         "text": "Twelve sailors are equally, gravely ill. Instead of "
                 "trusting opinion, you will run a FAIR TEST — the first of "
                 "its kind — to let the evidence itself reveal the cure. "
                 "First, you must design it correctly.",
         "label": "Objective: find the cure by experiment"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(_design_scene(manager, attempts)),
        title="The Sailors' Curse", accent=T.BLUE)
