"""Case 3 — The Sailors' Curse (James Lind's 1747 scurvy trial).

Teaching goals:
* Curiosity-first: the player observes the trial without health numbers,
  reading recovery from sailor figures and status labels alone.
* The captain's Day-3 interruption teaches why you cannot stop a trial early
  even when you have a strong hunch.
* Ranking all six pairs before the reveal commits the player to a prediction
  — the answer is never shown until they have committed.
* The final question asks WHY the controlled comparison mattered, not just
  WHAT worked — because the player already knows WHAT from the ranking reveal.
"""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

REMEDIES = [
    ("Cider",             [18, 22, 27, 31, 34, 36, 38]),
    ("Elixir of vitriol", [18, 19, 20, 21, 21, 22, 22]),
    ("Vinegar",           [18, 20, 21, 22, 23, 24, 24]),
    ("Seawater",          [18, 17, 16, 14, 13, 12, 11]),
    ("Oranges & lemons",  [18, 30, 48, 66, 82, 92, 98]),
    ("Barley & nutmeg",   [18, 20, 22, 23, 24, 25, 26]),
]
CITRUS_INDEX = 4
SEAWATER_INDEX = 3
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


def _card_rect(i, ch=170):
    """Return the pygame.Rect for remedy card i in the 3-column grid."""
    cols, cw, gap = 3, 320, 20
    x0 = (T.WIDTH - (cols * cw + (cols - 1) * gap)) // 2
    return pygame.Rect(
        x0 + (i % cols) * (cw + gap),
        145 + (i // cols) * (ch + gap),
        cw, ch,
    )


def _draw_sailor(surf, center, health):
    """Pale/greenish when ill, ruddy when well."""
    cx, cy = center
    t = max(0.0, min(1.0, (health - 15) / 80))
    skin = (int(150 + 70 * t), int(160 + 20 * t),
            int(140 * (1 - t) + 120 * t))
    pygame.draw.circle(surf, skin, (cx, cy - 14), 9)
    pygame.draw.rect(surf, T.BLUE, (cx - 9, cy - 6, 18, 22), border_radius=4)
    if health < 30:
        pygame.draw.line(surf, (90, 40, 40), (cx - 4, cy - 11),
                         (cx + 4, cy - 11), 2)


# ---------------------------------------------------------------------------
class LindTrialScene(Scene):
    """The live trial: six days, six remedy pairs, no health numbers — just sailors."""

    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.day = 0
        self.anim = 0.0
        self._captain_triggered = False
        self.captain_phase = "none"   # "none" | "prompt" | "stopped" | "held"

        cx = T.WIDTH // 2
        self.next_btn = ui.Button(
            (cx - 320, T.HEIGHT - 72, 300, 50),
            "Advance one day  »", self._advance, color=T.BLUE)
        self.done_btn = ui.Button(
            (cx + 20, T.HEIGHT - 72, 300, 50),
            "Judge the sailors  »", self._finish,
            color=T.GREEN, enabled=False)
        self.back_btn = ui.Button(
            (40, T.HEIGHT - 62, 120, 42), "« Menu",
            self._menu, color=T.PAPER_DARK, text_color=T.INK_SOFT, size=18)

        # Captain interrupt buttons (shown inside overlay)
        self.hold_btn = ui.Button(
            (cx - 290, 444, 265, 50),
            "Hold — 3 more days", self._hold_protocol, color=T.BLUE)
        self.stop_btn = ui.Button(
            (cx + 25, 444, 265, 50),
            "Stop — give all citrus now", self._stop_trial, color=T.CRIMSON)
        self.resume_btn = ui.Button(
            (cx - 165, 444, 330, 50),
            "Resume the trial  »", self._resume, color=T.GREEN)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _advance(self):
        if self.captain_phase != "none":
            return
        if self.day < MAX_DAY:
            self.day += 1
        if self.day == 3 and not self._captain_triggered:
            self._captain_triggered = True
            self.captain_phase = "prompt"
            self.next_btn.enabled = False
            return
        if self.day >= MAX_DAY:
            self.done_btn.enabled = True
            self.next_btn.enabled = False

    def _hold_protocol(self):
        self.captain_phase = "held"

    def _stop_trial(self):
        self.captain_phase = "stopped"
        self.attempts["wrong"] = self.attempts.get("wrong", 0) + 1

    def _resume(self):
        self.captain_phase = "none"
        if self.day >= MAX_DAY:
            self.done_btn.enabled = True
        else:
            self.next_btn.enabled = True

    def _finish(self):
        self.go(RankScene(self.manager, self.attempts))

    def handle_event(self, event):
        self.back_btn.handle(event)
        if self.captain_phase == "prompt":
            self.hold_btn.handle(event)
            self.stop_btn.handle(event)
        elif self.captain_phase in ("stopped", "held"):
            self.resume_btn.handle(event)
        else:
            self.next_btn.handle(event)
            self.done_btn.handle(event)

    def update(self, dt):
        self.anim += (self.day - self.anim) * min(1.0, dt * 4)

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("The Ship's Trial — HMS Salisbury", 28,
                  T.INK, "serif", bold=True), (60, 56))
        surf.blit(ui.render_text(
            "Same food, quarters, and rest for all. One thing changes per pair. "
            "Watch carefully — who is recovering?",
            18, T.INK_SOFT, italic=True), (62, 98))
        surf.blit(ui.render_text(f"Day {self.day} of {MAX_DAY}", 24,
                  T.BLUE, bold=True), (T.WIDTH - 220, 62))

        for i, (name, series) in enumerate(REMEDIES):
            self._draw_pair(surf, _card_rect(i), name, series)

        if self.captain_phase == "none":
            self.next_btn.draw(surf)
            if self.day >= MAX_DAY:
                self.done_btn.draw(surf)
        elif self.captain_phase == "prompt":
            self._draw_overlay(surf,
                "The Captain's Order — Day 3", T.GOLD,
                "The captain storms in: \"Lind — those two men on citrus are up "
                "and about. Give EVERYONE the oranges now. We can't lose more men.\"\n\n"
                "Three days in, citrus looks promising — but the other pairs are not "
                "finished. If you stop now, can you truly say it was the citrus and "
                "not the rest, the food, or chance?")
            self.hold_btn.draw(surf)
            self.stop_btn.draw(surf)
        elif self.captain_phase == "stopped":
            self._draw_overlay(surf,
                "A Hunch Is Not Proof", T.CRIMSON,
                "You end the trial and give everyone citrus. The men recover — but "
                "back in London the Navy asks: how do you KNOW it was the citrus? "
                "Could it have been rest? Fresh food? A lucky turn in the weather?\n\n"
                "Without finishing the comparison, the other five remedies were never "
                "ruled out. You have a strong hunch — not proof. Finish the trial.")
            self.resume_btn.label = "Resume the trial — finish the comparison  »"
            self.resume_btn.draw(surf)
        elif self.captain_phase == "held":
            self._draw_overlay(surf,
                "Holding the Protocol", T.BLUE,
                "\"Three more days, Captain. Every pair must finish or the comparison "
                "means nothing.\"\n\n"
                "He is frustrated — but you hold firm. The men on seawater worsen; "
                "the citrus pair grows stronger by the day. This is what a fair test "
                "demands: patience, and every group reaching the end.")
            self.resume_btn.label = "Continue the trial  »"
            self.resume_btn.draw(surf)

        self.back_btn.draw(surf)

    def _draw_pair(self, surf, r, name, series):
        lo = int(self.anim)
        frac = self.anim - lo
        hi = min(lo + 1, MAX_DAY)
        val = series[lo] + (series[hi] - series[lo]) * frac
        label, col = _status(val)

        ui.draw_panel(surf, r, color=T.PANEL, line=T.PANEL_LINE, radius=12)
        surf.blit(ui.render_text(name, 20, T.INK, bold=True),
                  (r.x + 16, r.y + 10))
        surf.blit(ui.render_text("Given twice daily", 13, T.INK_SOFT, italic=True),
                  (r.x + 16, r.y + 32))
        for s in range(2):
            _draw_sailor(surf, (r.x + 44 + s * 60, r.y + 108), val)
        surf.blit(ui.render_text(label, 16, col, bold=True),
                  (r.x + 150, r.y + 112))

    def _draw_overlay(self, surf, title, accent_col, body):
        cx = T.WIDTH // 2
        dim = pygame.Surface((T.WIDTH, T.HEIGHT), pygame.SRCALPHA)
        dim.fill((30, 24, 18, 195))
        surf.blit(dim, (0, 0))
        box = pygame.Rect(cx - 360, 188, 720, 240)
        ui.draw_panel(surf, box, color=T.PANEL, line=accent_col, radius=16)
        surf.blit(ui.render_text(title, 24, accent_col, bold=True),
                  (box.x + 28, box.y + 18))
        pygame.draw.line(surf, T.PANEL_LINE,
                         (box.x + 24, box.y + 54), (box.right - 24, box.y + 54), 1)
        ui.draw_paragraph(surf, body, (box.x + 28, box.y + 64),
                          box.w - 56, size=17, color=T.INK)


# ---------------------------------------------------------------------------
class RankScene(Scene):
    """Player ranks all six pairs by observed recovery — then sees the reveal."""

    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.ranking = []        # remedy indices in order: best first
        self.revealed = False
        self._anim = 0.0         # 0 → 1 for bar fill animation on reveal
        self._reveal_msg = ""

        cx = T.WIDTH // 2
        self.reveal_btn = ui.Button(
            (cx - 155, T.HEIGHT - 72, 310, 50),
            "Reveal the results  »", self._reveal,
            color=T.GREEN, enabled=False)
        self.continue_btn = ui.Button(
            (cx - 155, T.HEIGHT - 72, 310, 50),
            "Report to the Navy  »", self._continue,
            color=T.ACCENT, enabled=False)
        self.back_btn = ui.Button(
            (40, T.HEIGHT - 62, 120, 42), "« Menu",
            self._menu, color=T.PAPER_DARK, text_color=T.INK_SOFT, size=18)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _reveal(self):
        self.revealed = True
        self._anim = 0.0
        if self.ranking and self.ranking[0] == CITRUS_INDEX:
            self._reveal_msg = (
                "You spotted it — citrus recovered fastest. Sharp detective's eye.")
        else:
            pos = (self.ranking.index(CITRUS_INDEX) + 1
                   if CITRUS_INDEX in self.ranking else "?")
            self._reveal_msg = (
                f"You ranked citrus #{pos}. It was #1 — by a very wide margin.")
            self.attempts["wrong"] = self.attempts.get("wrong", 0) + 1

    def _continue(self):
        self.go(_conclude_scene(self.manager, self.attempts))

    def handle_event(self, event):
        self.back_btn.handle(event)
        if not self.revealed:
            self.reveal_btn.handle(event)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._click(event.pos)
        else:
            self.continue_btn.handle(event)

    def _click(self, pos):
        for i in range(len(REMEDIES)):
            if i not in self.ranking and _card_rect(i).collidepoint(pos):
                self.ranking.append(i)
                if len(self.ranking) == len(REMEDIES):
                    self.reveal_btn.enabled = True
                break

    def update(self, dt):
        if self.revealed:
            self._anim = min(1.0, self._anim + dt * 0.85)
            if self._anim >= 1.0:
                self.continue_btn.enabled = True

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("Day 6 — Read the Evidence", 28,
                  T.INK, "serif", bold=True), (60, 56))

        if not self.revealed:
            surf.blit(ui.render_text(
                "Rank every pair from most recovered (#1) to least. "
                "Click a pair to assign the next rank. Trust your eyes.",
                18, T.INK_SOFT, italic=True), (62, 98))
        else:
            surf.blit(ui.render_text(
                "The results are in. How close was your detective's eye?",
                18, T.INK_SOFT, italic=True), (62, 98))
            if self._reveal_msg:
                col = T.GREEN if self.ranking[0] == CITRUS_INDEX else T.CRIMSON
                surf.blit(ui.render_text(self._reveal_msg, 18, col, bold=True),
                          (62, 122))

        next_rank = len(self.ranking) + 1

        for i, (name, series) in enumerate(REMEDIES):
            r = _card_rect(i)
            val = series[MAX_DAY]
            label, col = _status(val)
            ranked = i in self.ranking
            rank_pos = self.ranking.index(i) + 1 if ranked else None

            border = T.GREEN if (self.revealed and i == CITRUS_INDEX) else T.PANEL_LINE
            ui.draw_panel(surf, r, color=T.PANEL, line=border, radius=12)

            surf.blit(ui.render_text(name, 20, T.INK, bold=True),
                      (r.x + 16, r.y + 10))
            surf.blit(ui.render_text("Given twice daily", 13, T.INK_SOFT, italic=True),
                      (r.x + 16, r.y + 32))

            for s in range(2):
                _draw_sailor(surf, (r.x + 44 + s * 60, r.y + 108), val)

            surf.blit(ui.render_text(label, 16, col, bold=True),
                      (r.x + 150, r.y + 94))

            # Health bar appears only on reveal
            if self.revealed:
                bar = pygame.Rect(r.x + 150, r.y + 118, 148, 14)
                pygame.draw.rect(surf, (218, 210, 194), bar, border_radius=6)
                fill = bar.copy()
                fill.w = int(bar.w * val / 100 * self._anim)
                pygame.draw.rect(surf, col, fill, border_radius=6)
                pygame.draw.rect(surf, T.INK_SOFT, bar, 1, border_radius=6)
                surf.blit(ui.render_text(f"{int(val * self._anim)}%", 14, T.INK_SOFT),
                          (r.x + 150, r.y + 136))

            # Dim ranked cards before reveal so unranked ones stand out
            if ranked and not self.revealed:
                dim = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
                dim.fill((200, 190, 170, 110))
                surf.blit(dim, r.topleft)

            # Rank badge
            if rank_pos is not None:
                bc, by = r.right - 26, r.y + 24
                if self.revealed:
                    good = ((rank_pos == 1 and i == CITRUS_INDEX) or
                            (rank_pos == len(REMEDIES) and i == SEAWATER_INDEX))
                    wrong_top = rank_pos == 1 and i != CITRUS_INDEX
                    badge_col = (T.GREEN if good
                                 else T.CRIMSON if wrong_top else T.ACCENT)
                else:
                    badge_col = T.ACCENT
                pygame.draw.circle(surf, badge_col, (bc, by), 18)
                lbl = ui.render_text(str(rank_pos), 17, (255, 255, 255), bold=True)
                surf.blit(lbl, (bc - lbl.get_width() // 2,
                                by - lbl.get_height() // 2))
            elif not self.revealed:
                hint = ui.render_text(f"#{next_rank}?", 14, T.INK_SOFT, italic=True)
                surf.blit(hint, (r.right - hint.get_width() - 10, r.y + 14))

        if not self.revealed:
            self.reveal_btn.draw(surf)
        else:
            self.continue_btn.draw(surf)
        self.back_btn.draw(surf)


# ---------------------------------------------------------------------------
def _conclude_scene(manager, attempts):
    """The player already knows WHAT won — now ask WHY the comparison mattered."""
    options = [
        {"text": "It compared six remedies: citrus didn't just improve — it "
                 "improved FAR MORE than everything else. That gap is the proof.",
         "correct": True,
         "feedback": "Exactly. One recovery in isolation could be luck, rest, or "
         "fresh air. But five other groups on different remedies stayed sick while "
         "citrus recovered fully — the comparison rules every alternative out. That "
         "is what a controlled trial adds that no hunch can."},
        {"text": "The citrus men recovered, so the trial just confirmed what "
                 "the captain already suspected anyway",
         "correct": False,
         "feedback": "The captain had a feeling — but feelings cannot tell you "
         "whether cider (which also improved a little) might be equally good. "
         "Without comparing all six groups you cannot know if citrus is the cure "
         "or if several things work. The trial does not just confirm a hunch — "
         "it measures the difference precisely."},
        {"text": "You could have given everyone citrus on Day 1 and saved "
                 "the sickest sailors days sooner",
         "correct": False,
         "feedback": "Some would have recovered — but you would have no way to "
         "know WHY. Was it the citrus? The rest at sea? A natural turn? The "
         "comparison is the only thing that rules those out. Speed saves a "
         "handful today; proof saves thousands of future sailors."},
    ]
    return DecisionScene(
        manager,
        title="Why Did the Comparison Matter?",
        prompt="Citrus clearly won. But the captain says his instinct alone "
               "would have told him the same thing — without a six-day trial. "
               "What does the controlled comparison prove that a hunch cannot?",
        subtitle="This is the hardest question in science — and the most "
                 "important one Lind ever answered.",
        options=options,
        accent=T.BLUE,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts)),
    )


def _debrief(manager, attempts):
    pages = [
        {"speaker": "The Result",
         "text": "The two sailors on oranges and lemons were nearly fit for "
                 "duty within a week. Every other pair stayed ill. By keeping "
                 "everything else identical, Lind proved it was the citrus — "
                 "not rest, not luck, not sea air — that cures scurvy.",
         "label": "Case 3 — The Sailors' Curse"},
        {"speaker": "Why it mattered",
         "text": "This was one of the first CONTROLLED experiments in medical "
                 "history. Its secret is fairness: change just one thing and "
                 "compare against groups that didn't get it. The same logic "
                 "tests every medicine and vaccine we use today.",
         "label": "The controlled trial"},
        {"speaker": "Your detective toolkit",
         "text": "• A fair test changes ONE variable and holds the rest fixed.\n"
                 "• Comparison groups rule out luck and natural recovery.\n"
                 "• You cannot stop a trial early — the comparison only works "
                 "when every group reaches the finish line.\n"
                 "• Curiosity plus patience beats a strong hunch every time."},
    ]
    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "A controlled experiment changes one variable and holds the rest fixed.",
        "Comparison groups rule out luck, rest, and natural recovery.",
        "Stopping a trial early leaves the other remedies un-ruled-out.",
    ]
    real = ("James Lind ran this trial aboard HMS Salisbury in 1747. Decades "
            "later the Royal Navy issued lemon and lime juice to all sailors — "
            "which is why British sailors were nicknamed 'limeys'. The active "
            "ingredient, vitamin C, was not identified until 1932.")
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "scurvy", stars, takeaways, real)),
        title="Case Debrief", accent=T.BLUE)


def _design_scene(manager, attempts):
    options = [
        {"text": "Split them into 6 pairs, give each pair a DIFFERENT remedy, "
                 "and keep their food, quarters and rest identical",
         "correct": True,
         "feedback": "This is a fair test. Because everything except the "
         "remedy is the same, any difference in recovery must be caused by "
         "the remedy itself — and six groups let you COMPARE them side by "
         "side. Let the trial begin."},
        {"text": "Give all twelve sailors the same citrus fruit, since you "
                 "already suspect it works",
         "correct": False,
         "feedback": "If everyone gets the same thing and improves, how would "
         "you know it was the fruit and not simply rest or time? Without a "
         "COMPARISON group getting something different, you cannot prove the "
         "cause. A fair test needs groups to compare."},
        {"text": "Give each pair a different remedy AND feed each pair a "
                 "different diet to keep it interesting",
         "correct": False,
         "feedback": "Now you have changed TWO things at once — remedy and "
         "diet. If a pair recovers, was it the remedy or the diet? This is "
         "called confounding: mixing variables so you cannot tell which one "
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
         "text": "Twelve sailors are equally, gravely ill. Instead of trusting "
                 "opinion, you will run a FAIR TEST — the first of its kind — "
                 "to let the evidence itself reveal the cure. First, you must "
                 "design it correctly.",
         "label": "Objective: find the cure by experiment"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(_design_scene(manager, attempts)),
        title="The Sailors' Curse", accent=T.BLUE)
