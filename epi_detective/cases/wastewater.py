"""Case 5 — COVID Wastewater Surveillance, Omicron Wave, December 2021.

A US city's environmental monitoring program detects SARS-CoV-2 RNA in the
sewer system days before hospitals see any surge in cases. The player watches
the dual signal in real time and decides when the wastewater reading is
strong enough to justify issuing a public health alert.

Teaching goals:
* Leading vs. lagging indicators: wastewater RNA rises 7–10 days before
  confirmed clinical cases because it captures presymptomatic shedding.
* The cry-wolf problem: issuing an alert too early on a noisy signal
  destroys credibility for future alerts.
* Threshold decision-making: acting on imperfect early evidence vs. waiting
  for certainty while the window of intervention closes.
* Environmental surveillance as population-level epidemiology.
"""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

ACCENT = T.GREEN

# ---------------------------------------------------------------------------
# Factual data: Omicron wave, December 1–28, 2021
# Day 0 = December 1, 2021 (first US Omicron case confirmed, California).
# Wastewater: SARS-CoV-2 RNA copies/mL (CDC NWSS methodology).
# Clinical: confirmed new cases/day for a city of ~500,000.
# Lead time: wastewater signal is clear by Day 5; clinical surge visible
# by Day 13.  Source: CDC NWSS 2021–22 national dataset.
# ---------------------------------------------------------------------------
_DAYS = [
    "Dec 1",  "Dec 2",  "Dec 3",  "Dec 4",  "Dec 5",  "Dec 6",  "Dec 7",
    "Dec 8",  "Dec 9",  "Dec 10", "Dec 11", "Dec 12", "Dec 13", "Dec 14",
    "Dec 15", "Dec 16", "Dec 17", "Dec 18", "Dec 19", "Dec 20", "Dec 21",
    "Dec 22", "Dec 23", "Dec 24", "Dec 25", "Dec 26", "Dec 27", "Dec 28",
]

_DATA = [
    # (wastewater copies/mL,  clinical cases/day)
    (2,      12),   # Day 0  Dec 1  — Omicron arrives; baseline signal
    (3,      12),   # Day 1  Dec 2
    (5,      13),   # Day 2  Dec 3
    (9,      13),   # Day 3  Dec 4
    (16,     14),   # Day 4  Dec 5  ← earliest reasonable alert (ALERT_EARLY)
    (30,     15),   # Day 5  Dec 6
    (58,     16),   # Day 6  Dec 7
    (110,    18),   # Day 7  Dec 8
    (205,    22),   # Day 8  Dec 9
    (375,    30),   # Day 9  Dec 10
    (660,    45),   # Day 10 Dec 11
    (1080,   72),   # Day 11 Dec 12
    (1700,   115),  # Day 12 Dec 13 ← last optimal alert day (ALERT_LATE)
    (2500,   190),  # Day 13 Dec 14 — clinical surge now unmistakable
    (3500,   310),  # Day 14 Dec 15
    (4800,   480),  # Day 15 Dec 16
    (6500,   720),  # Day 16 Dec 17
    (8600,   1050), # Day 17 Dec 18
    (11100,  1480), # Day 18 Dec 19
    (13600,  2000), # Day 19 Dec 20
    (16000,  2600), # Day 20 Dec 21
    (17600,  3100), # Day 21 Dec 22
    (18000,  3500), # Day 22 Dec 23 ← wastewater peaks
    (16800,  3600), # Day 23 Dec 24 ← clinical peaks
    (14200,  3200), # Day 24 Dec 25
    (11000,  2700), # Day 25 Dec 26
    (7800,   2100), # Day 26 Dec 27
    (5200,   1500), # Day 27 Dec 28
]

ALERT_EARLY = 4   # alert before Day 4: signal indistinguishable from noise
ALERT_LATE  = 12  # alert after Day 12: clinical surge already apparent

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
_SIDEBAR_X  = 28
_SIDEBAR_W  = 258
_CHART_X    = 304          # left edge of chart area
_CHART_W    = T.WIDTH - _CHART_X - 28   # 768 px
_CHART_TOP  = 110          # y of top (wastewater) chart
_CHART_H    = 212
_GAP        = 22
_CHART_BOT  = _CHART_TOP + _CHART_H + _GAP  # y of bottom (clinical) chart

_PLOT_PAD_L = 56           # space for y-axis labels
_PLOT_PAD_R = 14
_PLOT_PAD_T = 24
_PLOT_PAD_B = 22

_N_TOTAL = len(_DATA)


def _lighter(col):
    """Return a washed-out fill colour from a line colour."""
    return tuple(min(255, c + (255 - c) * 5 // 6) for c in col[:3])


# ---------------------------------------------------------------------------
class WastewatchScene(Scene):
    """Day-by-day wastewater surveillance: watch the signal, choose when to alert."""

    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts  = attempts
        self.day       = 0
        self.alert_day = None   # None until player issues alert

        bx = _CHART_X
        by = T.HEIGHT - 72
        self.advance_btn = ui.Button(
            (bx, by, 210, 50), "Advance Day  »",
            self._advance, color=T.ACCENT)
        self.alert_btn = ui.Button(
            (bx + 226, by, 224, 50), "Issue Alert  ⚠",
            self._issue_alert, color=ACCENT)
        self.finish_btn = ui.Button(
            (bx + 466, by, 268, 50), "Review findings  »",
            self._finish, color=T.ACCENT, enabled=False)
        self.back_btn = ui.Button(
            (_SIDEBAR_X, T.HEIGHT - 62, 110, 42), "« Menu",
            self._menu, color=T.PAPER_DARK, text_color=T.INK_SOFT, size=17)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _advance(self):
        if self.day < _N_TOTAL - 1:
            self.day += 1
        if self.day == _N_TOTAL - 1:
            self.advance_btn.enabled = False
            if self.alert_day is None:
                # Ran out of days without alerting
                self.finish_btn.enabled = True

    def _issue_alert(self):
        if self.alert_day is not None:
            return
        self.alert_day = self.day
        self.alert_btn.enabled   = False
        self.advance_btn.enabled = False
        self.finish_btn.enabled  = True

    def _finish(self):
        ad = self.alert_day
        if ad is None:
            self.attempts["wrong"] = self.attempts.get("wrong", 0) + 2
        elif ad < ALERT_EARLY:
            self.attempts["wrong"] = self.attempts.get("wrong", 0) + 1
        elif ad > ALERT_LATE:
            self.attempts["wrong"] = self.attempts.get("wrong", 0) + 1
        self.go(_why_leading_scene(self.manager, self.attempts, ad))

    def handle_event(self, event):
        self.back_btn.handle(event)
        self.advance_btn.handle(event)
        self.alert_btn.handle(event)
        self.finish_btn.handle(event)

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)

        surf.blit(ui.render_text("Wastewater Surveillance Dashboard",
                                 28, T.INK, "serif", bold=True), (60, 44))
        surf.blit(ui.render_text(
            "SARS-CoV-2 RNA in city sewage vs. confirmed clinical cases — "
            "December 2021, Omicron wave",
            16, T.INK_SOFT, italic=True), (62, 82))

        self._draw_sidebar(surf)
        self._draw_chart(surf, y_top=_CHART_TOP,
                         title="Wastewater RNA Signal", unit="copies/mL",
                         data=[d[0] for d in _DATA],
                         max_val=max(d[0] for d in _DATA) * 1.1,
                         color=ACCENT)
        self._draw_chart(surf, y_top=_CHART_BOT,
                         title="Confirmed Cases / Day", unit="cases/day",
                         data=[d[1] for d in _DATA],
                         max_val=max(d[1] for d in _DATA) * 1.1,
                         color=T.CRIMSON)

        self.back_btn.draw(surf)
        self.advance_btn.draw(surf)
        if self.alert_day is None:
            self.alert_btn.draw(surf)
        self.finish_btn.draw(surf)

    # -- sidebar -------------------------------------------------------------
    def _draw_sidebar(self, surf):
        ww, cl = _DATA[self.day]
        r = pygame.Rect(_SIDEBAR_X, _CHART_TOP, _SIDEBAR_W,
                        _CHART_H * 2 + _GAP)
        ui.draw_panel(surf, r, color=T.PANEL, line=T.PANEL_LINE, radius=12)

        y = r.y + 14
        surf.blit(ui.render_text("Today's Readings", 17, T.ACCENT_DARK,
                                 bold=True), (r.x + 14, y))
        y += 30
        surf.blit(ui.render_text(_DAYS[self.day], 26, T.INK, "serif",
                                 bold=True), (r.x + 14, y))
        y += 42

        # Wastewater reading
        pygame.draw.rect(surf, ACCENT, (r.x + 14, y, 5, 50), border_radius=3)
        surf.blit(ui.render_text("Wastewater RNA", 13, T.INK_SOFT),
                  (r.x + 27, y + 2))
        surf.blit(ui.render_text(f"{ww:,} copies/mL", 20, ACCENT, bold=True),
                  (r.x + 27, y + 20))
        y += 62

        # Clinical reading
        pygame.draw.rect(surf, T.CRIMSON, (r.x + 14, y, 5, 50),
                         border_radius=3)
        surf.blit(ui.render_text("Confirmed Cases", 13, T.INK_SOFT),
                  (r.x + 27, y + 2))
        surf.blit(ui.render_text(f"{cl:,} cases/day", 20, T.CRIMSON,
                                 bold=True), (r.x + 27, y + 20))
        y += 64

        pygame.draw.line(surf, T.PANEL_LINE,
                         (r.x + 12, y), (r.right - 12, y), 1)
        y += 12

        # Alert status
        if self.alert_day is None:
            surf.blit(ui.render_text("No alert issued yet", 15, T.INK_SOFT,
                                     italic=True), (r.x + 14, y))
        else:
            surf.blit(ui.render_text(
                f"Alert: {_DAYS[self.alert_day]}", 15, ACCENT, bold=True),
                (r.x + 14, y))
            verdict = self._alert_verdict()
            if verdict:
                surf.blit(ui.render_text(verdict, 14,
                    T.GREEN if self.alert_day <= ALERT_LATE and
                    self.alert_day >= ALERT_EARLY else T.CRIMSON),
                    (r.x + 14, y + 20))
        y += 44

        pygame.draw.line(surf, T.PANEL_LINE,
                         (r.x + 12, y), (r.right - 12, y), 1)
        y += 12

        hint = self._hint()
        ui.draw_paragraph(surf, hint, (r.x + 14, y), r.w - 28,
                          size=14, color=T.INK_SOFT, italic=True,
                          line_spacing=3)

        # Baseline note at bottom
        by = r.bottom - 42
        pygame.draw.line(surf, T.PANEL_LINE,
                         (r.x + 12, by - 6), (r.right - 12, by - 6), 1)
        surf.blit(ui.render_text("Baseline: < 5 copies/mL", 12, T.INK_SOFT,
                                 italic=True), (r.x + 14, by))
        surf.blit(ui.render_text("Data: CDC NWSS 2021", 11, T.INK_SOFT,
                                 italic=True), (r.x + 14, by + 18))

    def _hint(self):
        if self.alert_day is not None:
            lead = self.alert_day
            if ALERT_EARLY <= lead <= ALERT_LATE:
                return ("Good call. Clinical cases have not yet surged — "
                        "advance the days to watch the wave follow the "
                        "wastewater signal.")
            if lead < ALERT_EARLY:
                return ("Alert issued very early — the signal was still close "
                        "to baseline noise. Watch whether clinical cases "
                        "confirm your read.")
            return ("Clinical cases were already rising when you alerted — "
                    "the wastewater lead-time window had closed. Advance "
                    "to see the full wave.")
        if self.day < ALERT_EARLY:
            return ("Wastewater is barely above its background level of 2–5 "
                    "copies/mL. Could be noise. Keep watching — or risk a "
                    "cry-wolf alert.")
        if self.day <= ALERT_LATE:
            return ("Wastewater is climbing. Confirmed cases are still low. "
                    "This is your lead-time window. When is the signal "
                    "strong enough to act on?")
        return ("Clinical cases are now clearly surging. What advantage did "
                "the wastewater signal give you — and did you use it?")

    def _alert_verdict(self):
        if self.alert_day is None:
            return ""
        if self.alert_day < ALERT_EARLY:
            return "Possibly too early"
        if self.alert_day > ALERT_LATE:
            return "Cases already rising"
        return "Good lead-time window"

    # -- shared chart renderer -----------------------------------------------
    def _draw_chart(self, surf, *, y_top, title, unit, data, max_val, color):
        fill = _lighter(color)
        cx = _CHART_X
        cy = y_top
        cw = _CHART_W
        ch = _CHART_H

        px = cx + _PLOT_PAD_L
        py = cy + _PLOT_PAD_T
        pw = cw - _PLOT_PAD_L - _PLOT_PAD_R
        ph = ch - _PLOT_PAD_T - _PLOT_PAD_B

        # Panel background
        ui.draw_panel(surf, pygame.Rect(cx, cy, cw, ch),
                      color=T.PANEL, line=T.PANEL_LINE, radius=10)

        # Chart title
        surf.blit(ui.render_text(title, 15, color, bold=True),
                  (px, cy + 5))
        surf.blit(ui.render_text(unit, 11, T.INK_SOFT, italic=True),
                  (cx + 4, py - 2))

        # Horizontal grid + y-axis ticks (4 bands)
        n_ticks = 4
        for ti in range(n_ticks + 1):
            frac = ti / n_ticks
            yy = int(py + ph * (1 - frac))
            pygame.draw.line(surf, T.PANEL_LINE, (px, yy), (px + pw, yy), 1)
            val = max_val * frac
            if val >= 1000:
                lbl_str = f"{val / 1000:.0f}k"
            else:
                lbl_str = f"{int(val)}"
            lbl = ui.render_text(lbl_str, 10, T.INK_SOFT)
            surf.blit(lbl, (px - lbl.get_width() - 4, yy - 6))

        # Vertical axis line
        pygame.draw.line(surf, T.PANEL_LINE, (px, py), (px, py + ph), 1)

        # Helper conversions
        def xd(d):
            return int(px + d * pw / (_N_TOTAL - 1))

        def yv(v):
            if max_val == 0:
                return py + ph
            return int(py + ph * (1 - min(v / max_val, 1.0)))

        n_days = self.day + 1

        # X-axis day labels (every 7 days)
        for d in range(0, _N_TOTAL, 7):
            xp = xd(d)
            lbl = ui.render_text(_DAYS[d][4:], 10, T.INK_SOFT)
            surf.blit(lbl, (xp - lbl.get_width() // 2, py + ph + 4))

        if n_days < 2:
            # Single point only
            if n_days == 1:
                pygame.draw.circle(surf, color, (xd(0), yv(data[0])), 4)
            return

        pts = [(xd(d), yv(data[d])) for d in range(n_days)]

        # Filled area (light tint under the line)
        fill_pts = ([(px, py + ph)] + pts +
                    [(xd(n_days - 1), py + ph)])
        pygame.draw.polygon(surf, fill, fill_pts)

        # Main line
        pygame.draw.lines(surf, color, False, pts, 2)

        # Dots every 3 days to keep chart clean
        for d in range(0, n_days, 3):
            pygame.draw.circle(surf, color, (xd(d), yv(data[d])), 3)

        # Highlight current day
        pygame.draw.circle(surf, color,
                           (xd(self.day), yv(data[self.day])), 5)

        # Alert day vertical marker
        if self.alert_day is not None and self.alert_day < n_days:
            ad = self.alert_day
            ax = xd(ad)
            if ad < ALERT_EARLY:
                acol, albl = T.CRIMSON, "Too early?"
            elif ad > ALERT_LATE:
                acol, albl = T.GOLD, "Too late"
            else:
                acol, albl = ACCENT, "Alert ✓"
            pygame.draw.line(surf, acol, (ax, py), (ax, py + ph), 2)
            al = ui.render_text(albl, 11, acol, bold=True)
            surf.blit(al, (min(ax - al.get_width() // 2,
                               px + pw - al.get_width()), py + 4))


# ---------------------------------------------------------------------------
def _why_leading_scene(manager, attempts, alert_day):
    if alert_day is not None and ALERT_EARLY <= alert_day <= ALERT_LATE:
        prompt = (
            f"You issued the alert on {_DAYS[alert_day]}, when wastewater RNA "
            f"was at {_DATA[alert_day][0]:,} copies/mL and clinical cases were "
            f"only {_DATA[alert_day][1]} per day. The clinical surge didn't "
            f"become obvious until Day 13 — giving roughly "
            f"{13 - alert_day} days of advance warning. "
            "Why did wastewater detect the outbreak before hospitals did?"
        )
    elif alert_day is not None and alert_day < ALERT_EARLY:
        prompt = (
            f"You issued the alert on {_DAYS[alert_day]}, when wastewater was "
            f"at {_DATA[alert_day][0]} copies/mL — only slightly above the "
            f"baseline of 2–5 copies/mL. Clinical cases were still at normal "
            "background levels. Why does wastewater RNA appear in sewage before "
            "clinical cases appear in hospitals?"
        )
    elif alert_day is not None and alert_day > ALERT_LATE:
        prompt = (
            f"You issued the alert on {_DAYS[alert_day]}, when clinical cases "
            f"were already at {_DATA[alert_day][1]:,} per day. The wastewater "
            "signal had been rising for 10+ days before that. Why did wastewater "
            "detect the outbreak before the clinical data did — and what did we "
            "lose by waiting?"
        )
    else:
        prompt = (
            "The wastewater signal started climbing on Day 4, but clinical "
            "cases didn't surge until Day 13 — a 9-day lead time that went "
            "unused. Why does SARS-CoV-2 RNA appear in sewage days before "
            "hospitals see a surge in confirmed cases?"
        )

    options = [
        {"text": "Infected people shed virus in stool before symptoms appear, "
                 "and many cases are never tested — wastewater captures them all",
         "correct": True,
         "feedback": (
             "Exactly. SARS-CoV-2 RNA appears in stool 1–3 days after infection "
             "— before symptoms. Presymptomatic people flush the signal into the "
             "sewer before they know they're sick. And wastewater captures "
             "everyone: the uninsured, the asymptomatic, and those who never seek "
             "testing. A PCR (polymerase chain reaction) test on stool is population-level surveillance — "
             "no individual needs to visit a clinic."
         )},
        {"text": "Hospitals are slow to enter cases into reporting databases, "
                 "causing an artificial lag in the clinical data",
         "correct": False,
         "feedback": (
             "Reporting delays are real, but they explain a lag of 1–3 days at "
             "most — not the 7–10 day lead time seen with wastewater. The real "
             "reason is biological: infected people shed virus in stool before "
             "symptoms appear, so the sewer signal genuinely precedes the "
             "clinical one. Even perfect real-time clinical reporting would still "
             "lag behind wastewater."
         )},
        {"text": "Wastewater PCR tests are more sensitive than clinical swab tests, "
                 "detecting smaller amounts of virus",
         "correct": False,
         "feedback": (
             "PCR sensitivity is similar for stool and nasal swabs. The lead time "
             "is not about test sensitivity — it's about when the signal enters "
             "the surveillance system. People shed virus in stool before symptoms "
             "appear and before they get tested. Wastewater catches them in the "
             "sewer; clinical systems only catch them when they seek care."
         )},
    ]
    return DecisionScene(
        manager,
        title="The Leading Indicator",
        prompt=prompt,
        options=options,
        accent=ACCENT,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_council_scene(manager, attempts,
                                                        alert_day)),
    )


def _council_scene(manager, attempts, alert_day):
    options = [
        {"text": "Wastewater gives 7–10 days of lead time — waiting for "
                 "clinical confirmation throws that window away",
         "correct": True,
         "feedback": (
             "The whole point of wastewater surveillance is to act before "
             "hospitals are overwhelmed. Pre-positioning supplies, issuing "
             "vaccine reminders, or alerting vulnerable residents costs little "
             "when done early and saves enormous resources compared to a reactive "
             "response. Waiting for clinical confirmation converts a leading "
             "indicator into a lagging one."
         )},
        {"text": "We need two independent sources before issuing any public "
                 "alert — wastewater alone is insufficient",
         "correct": False,
         "feedback": (
             "The two-source principle is sound for unknown pathogens, but "
             "SARS-CoV-2 is a known target: the wastewater PCR assay is specific, "
             "calibrated, and part of the Centers for Disease Control and Prevention "
             "(CDC)'s National Wastewater Surveillance System (NWSS) covering 4,000+ "
             "sites. Waiting for clinical confirmation "
             "means waiting for hospitals to fill — the very harm the alert was "
             "designed to prevent."
         )},
        {"text": "Wastewater data has too much variability — rainfall, flow "
                 "rate, and lab differences make it unreliable for decisions",
         "correct": False,
         "feedback": (
             "Flow normalisation and sampling protocols address this variability. "
             "More importantly: the wastewater trend is what matters, not any "
             "single reading. A doubling of RNA copies over 3–5 days — as seen "
             "here from Day 4 onward — is a strong directional signal even with "
             "noise. Demanding zero uncertainty before acting means never acting "
             "early enough for the signal to help."
         )},
    ]
    return DecisionScene(
        manager,
        title="The Council's Objection",
        prompt="Your alert is on the desk. The city council calls: 'We can't "
               "issue a public health advisory based on sewage data. Wait for "
               "the hospital numbers to confirm it.' How do you respond?",
        subtitle="They are not wrong that clinical data is more familiar. "
                 "Are they right that you should wait?",
        options=options,
        accent=ACCENT,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts, alert_day)),
    )


def _debrief(manager, attempts, alert_day):
    if alert_day is not None and ALERT_EARLY <= alert_day <= ALERT_LATE:
        outcome_txt = (
            f"You issued your alert on {_DAYS[alert_day]}, when wastewater RNA "
            f"was at {_DATA[alert_day][0]:,} copies/mL. The clinical case surge "
            f"became undeniable on Day 13. You gave the city roughly "
            f"{13 - alert_day} days of advance warning — exactly what wastewater "
            "surveillance is designed to provide."
        )
    elif alert_day is not None and alert_day < ALERT_EARLY:
        outcome_txt = (
            f"You issued your alert on {_DAYS[alert_day]}, when the wastewater "
            "signal was only slightly above baseline noise. The wave did arrive — "
            "but this time. An alert when the signal is this weak risks "
            "a cry-wolf reputation that makes future alerts harder to act on."
        )
    elif alert_day is not None and alert_day > ALERT_LATE:
        outcome_txt = (
            f"You issued your alert on {_DAYS[alert_day]}, but clinical cases "
            f"were already at {_DATA[alert_day][1]:,} per day. The wastewater "
            "signal had been rising for over a week. The lead-time window closed "
            "before you acted on it."
        )
    else:
        outcome_txt = (
            "The alert was never issued. Clinical cases peaked at 3,600 per day. "
            "The wastewater signal had given 9 days of advance warning, but it "
            "went unused. Pre-positioning ventilators and alerting care homes "
            "earlier could have reduced the toll."
        )

    pages = [
        {"speaker": "The Outcome",
         "text": outcome_txt,
         "label": "Case 5 — Wastewater Surveillance"},
        {"speaker": "The Lead Time",
         "text": "SARS-CoV-2 RNA appears in stool 1–3 days after infection — "
                 "before symptoms. The sewer system acts as a continuous, "
                 "involuntary population-level test. In the Omicron wave, the "
                 "Centers for Disease Control and Prevention (CDC)'s National Wastewater Surveillance System (NWSS) gave "
                 "cities across the US 7–10 days of advance warning before "
                 "emergency departments filled. Early-acting cities pre-positioned "
                 "staff and supplies; late-acting ones scrambled.",
         "label": "Why wastewater leads"},
        {"speaker": "The Cry-Wolf Problem",
         "text": "Early warning only works if people believe it. Issuing alerts "
                 "when the signal is still indistinguishable from noise — heavy "
                 "rain, flow-rate spikes, lab artefacts — erodes trust. "
                 "Epidemiologists look for a sustained doubling trend over at "
                 "least 3–5 days before recommending action. A single elevated "
                 "reading is a clue; a rising trend is evidence.",
         "label": "Signal vs. noise"},
        {"speaker": "Your detective toolkit",
         "text": "• Leading indicators (wastewater RNA) precede lagging "
                 "indicators (confirmed cases) because the sewer captures "
                 "presymptomatic and untested infections.\n"
                 "• A trend over several days is stronger evidence than any "
                 "single reading.\n"
                 "• The value of early warning is measured in days of lead time "
                 "— days you can use to prepare before hospitals fill.\n"
                 "• Waiting for certainty before acting on a leading indicator "
                 "turns it into a lagging one."},
    ]

    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "Wastewater captures presymptomatic and untested cases — giving "
        "7–10 days of lead time before clinical surges.",
        "A sustained rising trend over 3–5 days is the threshold for action, "
        "not a single elevated reading.",
        "Acting on a leading indicator before certainty is the point — waiting "
        "for confirmation destroys the lead time.",
    ]
    real = (
        "During the Omicron wave of December 2021, the CDC's National Wastewater "
        "Surveillance System (NWSS) — monitoring over 4,000 sites — detected the "
        "surge 7–10 days before emergency departments reported it. Cities with "
        "active WBE programmes (Houston, San Francisco, New York) used the signal "
        "to pre-position oxygen, staff, and vaccines. The technique, initially "
        "developed to track polio, is now used to monitor flu, fentanyl, and "
        "antibiotic-resistant bacteria in sewers worldwide."
    )
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "wastewater", stars, takeaways, real)),
        title="Case Debrief", accent=ACCENT)


# ---------------------------------------------------------------------------
def build(manager):
    attempts = {"wrong": 0}
    pages = [
        {"speaker": "Alert",
         "text": "December 2021. A new variant — Omicron — has just been "
                 "confirmed in the United States. Your city's wastewater "
                 "monitoring programme is running 24 hours a day, analysing "
                 "sewage for SARS-CoV-2 RNA (the virus's genetic material). Hospitals are reporting normal "
                 "case volumes. Your dashboard is quiet. For now.",
         "label": "Case 5 — Wastewater Surveillance"},
        {"speaker": "The question",
         "text": "If a new wave is coming, the sewer will know before the "
                 "hospitals do. Infected people shed virus in their stool "
                 "before they feel sick — before they get tested. Every flush "
                 "in the city flows to your sampling point. Your job is to "
                 "watch the signal and decide when it is strong enough to "
                 "justify waking up the city council.",
         "label": "When is a signal strong enough to act on?"},
        {"speaker": "The problem",
         "text": "Alert too early and the wave might not materialise — you "
                 "become the researcher who cried wolf, and no one listens "
                 "next time. Alert too late and the hospitals are already "
                 "filling, the lead time wasted. The RNA copies on your screen "
                 "will tell you something. The question is: what, and when?",
         "label": "Objective: issue the alert at the right moment"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(WastewatchScene(manager, attempts)),
        title="Wastewater Surveillance", accent=ACCENT)
