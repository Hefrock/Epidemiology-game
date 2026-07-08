"""Case 2 — The Healthy Carrier (Mary Mallon / 'Typhoid Mary', 1906).

Teaching goals:
* Contact tracing with a line-list matrix: people (rows) x outbreaks (columns).
* The failure-teaches twist: if you look ONLY at people who got sick, every
  outbreak has different victims and no link appears. The carrier is healthy.
* Switching to 'everyone present' reveals one person — the cook — at every
  outbreak, never ill: an asymptomatic carrier.
* Ends on the real ethical tension: liberty vs. protecting the public.
"""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine import icons
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

# Outbreak columns: (short label, year)
HOUSES = [
    ("Mamaro.", 1900),
    ("New York", 1901),
    ("Dark Hbr", 1902),
    ("Sands Pt", 1904),
    ("Oyster B.", 1906),
    ("Tuxedo", 1906),
    ("Park Ave", 1907),
]

# Presence per person across the 7 outbreaks (one char each):
#   '.' absent    'o' present & healthy    'x' present & fell ill
# Mary the cook is present & healthy at every outbreak; victims differ each time.
PEOPLE = [
    ("Mary Mallon",     "Cook",      "ooooooo"),   # the carrier — never ill
    ("James Coyle",     "Butler",    ".o.oo.."),   # decoy: healthy, not at all
    ("A. Coleman",      "Laundress", ".o...o."),   # decoy: healthy, not at all
    ("Gilsey family",   "Residents", "x......"),
    ("Thompson boy",    "Resident",  "x......"),
    ("Kessler girl",    "Resident",  ".x....."),
    ("Harbor guest",    "Guest",     "..x...."),
    ("Warren family",   "Residents", "...xx.."),
    ("Bowen daughter",  "Resident",  "....x.."),
    ("Aldrich family",  "Residents", ".....xx"),
    ("Park Ave maid",   "Maid",      "......x"),
]

CARRIER_INDEX = 0

# table geometry
TBL_X, TBL_Y = 60, 210
NAME_W = 200
COL_W = 63
ROW_H = 34
HEAD_H = 52


class MaryTraceScene(Scene):
    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.sick_only = True     # start on the misleading "only the sick" view
        self.selected = None      # selected person index
        self.accused_wrong = set()
        self.readout = ("You have seven typhoid outbreaks in seven wealthy "
                        "homes. Start by listing everyone who FELL ILL and "
                        "look for a name that appears again and again.")
        self.filter_btn = ui.Button((T.WIDTH - 330, 150, 290, 46),
                                     "View: only the sick", self._toggle,
                                     color=T.PURPLE)
        self.accuse_btn = ui.Button((T.WIDTH - 330, T.HEIGHT - 92, 290, 54),
                                     "Name the carrier  »", self._accuse,
                                     color=T.GREEN, enabled=False)
        self.back_btn = ui.Button((40, T.HEIGHT - 66, 120, 42), "« Menu",
                                   self._menu, color=T.PAPER_DARK,
                                   text_color=T.INK_SOFT, size=18)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _toggle(self):
        self.sick_only = not self.sick_only
        self.filter_btn.label = ("View: only the sick" if self.sick_only
                                 else "View: everyone present")
        if self.sick_only:
            self.readout = ("'Only the sick' view. Every outbreak has "
                            "DIFFERENT victims — no shared name. A dead end. "
                            "What if the source never got sick at all?")
        else:
            self.readout = ("Now every person PRESENT is listed, sick or not. "
                            "Look for one row that appears at every "
                            "outbreak — even though they never fell ill.")
        self.selected = None
        self.accuse_btn.enabled = False

    def _visible_rows(self):
        rows = []
        for i, (name, role, pat) in enumerate(PEOPLE):
            if self.sick_only and "x" not in pat:
                continue
            rows.append(i)
        return rows

    def handle_event(self, event):
        self.filter_btn.handle(event)
        self.accuse_btn.handle(event)
        self.back_btn.handle(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click_table(event.pos)

    def _click_table(self, pos):
        rows = self._visible_rows()
        for r_idx, i in enumerate(rows):
            y = TBL_Y + HEAD_H + r_idx * ROW_H
            row_rect = pygame.Rect(TBL_X, y, NAME_W + len(HOUSES) * COL_W,
                                   ROW_H)
            if row_rect.collidepoint(pos):
                self.selected = i
                self.accuse_btn.enabled = True
                name, role, pat = PEOPLE[i]
                present = pat.count("o") + pat.count("x")
                sick = pat.count("x")
                self.readout = (f"Selected: {name} ({role}). Present at "
                                f"{present} of 7 outbreaks; fell ill {sick} "
                                f"times.")
                return

    def _accuse(self):
        if self.selected is None:
            return
        i = self.selected
        name, role, pat = PEOPLE[i]
        if i == CARRIER_INDEX:
            self.go(_explain_scene(self.manager, self.attempts))
            return
        # wrong accusation — teach why
        self.accused_wrong.add(i)
        self.attempts["wrong"] = self.attempts.get("wrong", 0) + 1
        if "x" in pat:
            self.readout = (f"{name} FELL ILL — a victim, not the source, and "
                            f"only turns up at one outbreak. The carrier must "
                            f"link ALL of them and never sickens. Try 'View: "
                            f"everyone present'.")
        else:
            present = pat.count("o")
            self.readout = (f"Good — {name} is healthy, so you're thinking "
                            f"about carriers now. But {name} was at only "
                            f"{present} outbreaks, not all seven. Find the one "
                            f"person present at EVERY outbreak.")
        self.selected = None
        self.accuse_btn.enabled = False
        if not self.sick_only:
            self._toggle_hint()

    def _toggle_hint(self):
        pass

    def update(self, dt):
        pass

    # -- drawing ---------------------------------------------------------
    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("The Employment Records", 30, T.INK, "serif",
                  bold=True), (60, 70))
        surf.blit(ui.render_text(
            "Find the invisible link between seven typhoid outbreaks.", 20,
            T.INK_SOFT, italic=True), (62, 112))

        self._draw_table(surf)
        self._draw_sidebar(surf)
        self.filter_btn.draw(surf)
        self.back_btn.draw(surf)
        if self.selected is not None:
            self.accuse_btn.draw(surf)

    def _draw_table(self, surf):
        rows = self._visible_rows()
        table_w = NAME_W + len(HOUSES) * COL_W
        table_h = HEAD_H + len(rows) * ROW_H
        ui.draw_panel(surf, (TBL_X - 12, TBL_Y - 12, table_w + 24,
                             table_h + 24), color=T.PANEL, radius=10)

        # column headers
        for c, (label, year) in enumerate(HOUSES):
            cx = TBL_X + NAME_W + c * COL_W + COL_W // 2
            pygame.draw.line(surf, T.PANEL_LINE,
                             (TBL_X + NAME_W + c * COL_W, TBL_Y),
                             (TBL_X + NAME_W + c * COL_W, TBL_Y + table_h), 1)
            lab = ui.render_text(label, 13, T.INK, bold=True)
            surf.blit(lab, (cx - lab.get_width() // 2, TBL_Y + 6))
            yr = ui.render_text(str(year), 13, T.INK_SOFT)
            surf.blit(yr, (cx - yr.get_width() // 2, TBL_Y + 26))

        # rows
        for r_idx, i in enumerate(rows):
            name, role, pat = PEOPLE[i]
            y = TBL_Y + HEAD_H + r_idx * ROW_H
            if i == self.selected:
                pygame.draw.rect(surf, T.ACCENT_SOFT,
                                 (TBL_X, y, table_w, ROW_H))
            elif r_idx % 2 == 0:
                pygame.draw.rect(surf, (244, 239, 228),
                                 (TBL_X, y, table_w, ROW_H))
            nm = ui.render_text(name, 17, T.INK, bold=(i == CARRIER_INDEX
                                and not self.sick_only))
            surf.blit(nm, (TBL_X + 8, y + 6))
            rl = ui.render_text(role, 12, T.INK_SOFT)
            surf.blit(rl, (TBL_X + 8, y + ROW_H - 14))
            for c, ch in enumerate(pat):
                cx = TBL_X + NAME_W + c * COL_W + COL_W // 2
                cy = y + ROW_H // 2
                if ch == "o":
                    pygame.draw.circle(surf, T.ACCENT, (cx, cy), 8)
                    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 8, 2)
                elif ch == "x":
                    _draw_sick(surf, (cx, cy))

        # legend
        ly = TBL_Y + table_h + 22
        pygame.draw.circle(surf, T.ACCENT, (TBL_X + 8, ly), 8)
        surf.blit(ui.render_text("present & healthy", 15, T.INK_SOFT),
                  (TBL_X + 24, ly - 9))
        _draw_sick(surf, (TBL_X + 210, ly))
        surf.blit(ui.render_text("present & fell ill", 15, T.INK_SOFT),
                  (TBL_X + 226, ly - 9))

    def _draw_sidebar(self, surf):
        r = pygame.Rect(T.WIDTH - 346, 210, 306, 300)
        ui.draw_panel(surf, r, color=T.PANEL, line=T.PURPLE, radius=12)
        surf.blit(ui.render_text("Case Notes", 22, T.PURPLE, bold=True),
                  (r.x + 18, r.y + 14))
        ui.draw_paragraph(surf, self.readout, (r.x + 18, r.y + 52), r.w - 36,
                          size=17, color=T.INK)


def _draw_sick(surf, center):
    """A small red 'fell ill' figure."""
    cx, cy = center
    pygame.draw.circle(surf, T.CRIMSON, (cx, cy - 5), 5)
    pygame.draw.line(surf, T.CRIMSON, (cx, cy), (cx, cy + 7), 3)
    pygame.draw.line(surf, T.CRIMSON, (cx - 5, cy + 3), (cx + 5, cy + 3), 3)


# ---------------------------------------------------------------------------
def _explain_scene(manager, attempts):
    options = [
        {"text": "She carries the typhoid germ in her body but never feels "
                 "sick — a 'healthy carrier'",
         "correct": True,
         "feedback": "Correct. Some people carry a germ for years without "
         "symptoms. Mary's gallbladder harbours typhoid bacteria, which pass "
         "into her cooking. Because she feels perfectly well, no one — "
         "including Mary — suspects her."},
        {"text": "She is secretly poisoning the families on purpose",
         "correct": False,
         "feedback": "There is no evidence of intent, and disease detectives "
         "follow evidence, not blame. Mary genuinely feels healthy and does "
         "not believe she is dangerous. The germ spreads through her cooking "
         "without her knowing — that is what makes a carrier so hard to catch."},
        {"text": "The germ travels invisibly through the air of rich homes",
         "correct": False,
         "feedback": "The outbreaks don't follow buildings or air — they "
         "follow a PERSON from house to house. And notice her signature dish: "
         "ice cream with fresh peaches, never cooked, so nothing kills the "
         "germ. The link is Mary herself, not the air."},
    ]
    return DecisionScene(
        manager,
        title="How Is She Spreading It?",
        prompt="Mary the cook was present at all seven outbreaks yet never "
               "fell ill. How can a perfectly healthy person spread typhoid?",
        subtitle="Think about what 'healthy' really means here.",
        options=options,
        accent=T.PURPLE,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_ethics_scene(manager, attempts)),
    )


def _ethics_scene(manager, attempts):
    options = [
        {"text": "Stop her from cooking for others, offer treatment, and "
                 "explain WHY — protect the public while respecting her as a "
                 "person",
         "correct": True,
         "feedback": "This is the balance public health aims for: reduce the "
         "real danger (her cooking for others) using the least restriction "
         "needed, while treating the carrier fairly and honestly. Protecting "
         "people and respecting rights are not enemies — good policy seeks "
         "both."},
        {"text": "Lock her away on an island for life without explanation",
         "correct": False,
         "feedback": "This is close to what really happened — and it raises "
         "hard questions. Isolating someone who has committed no crime, "
         "possibly for life, is a serious loss of liberty. Could a less "
         "harsh option (a different job, treatment, honesty) protect people "
         "just as well? Public health must weigh liberty against safety."},
        {"text": "Do nothing — she feels fine, so it would be unfair to "
                 "restrict her at all",
         "correct": False,
         "feedback": "Her feelings are real, but the danger is also real: her "
         "cooking has sickened dozens and could kill. Ignoring that fails the "
         "families she cooks for. The goal isn't to do nothing OR to be "
         "cruel — it's to find the least restriction that keeps others safe."},
    ]
    return DecisionScene(
        manager,
        title="The Hardest Question",
        prompt="Mary has done nothing wrong on purpose, feels healthy, and "
               "needs to earn a living — yet her cooking keeps making people "
               "dangerously ill. As the public-health officer, what is the "
               "fairest action?",
        subtitle="There is no perfect answer. Epidemiology meets ethics here.",
        options=options,
        accent=T.PURPLE,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts)),
    )


def _debrief(manager, attempts):
    pages = [
        {"speaker": "The Investigation",
         "text": "By tracing WHO was present — not just who was sick — you "
                 "found the one thread linking seven outbreaks: Mary Mallon, "
                 "a cook who felt perfectly healthy. She is the first "
                 "asymptomatic typhoid carrier ever identified in North "
                 "America.",
         "label": "Case 2 — The Healthy Carrier"},
        {"speaker": "Why it mattered",
         "text": "Mary taught the world a frightening lesson: a person can "
                 "spread a deadly disease while feeling completely well. This "
                 "is why we trace CONTACTS, not just patients, and why food "
                 "handlers wash their hands — a healthy-looking person can "
                 "still carry a germ.",
         "label": "Asymptomatic transmission"},
        {"speaker": "Your detective toolkit",
         "text": "• Trace everyone PRESENT, not only the sick.\n"
                 "• A 'line list' matrix reveals who links every outbreak.\n"
                 "• Disease follows exposure, and public-health decisions "
                 "must balance protecting people with respecting their "
                 "rights."},
    ]
    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "Some carriers spread disease while feeling perfectly healthy.",
        "Contact tracing follows everyone present, not just patients.",
        "Public health must balance safety with individual liberty.",
    ]
    real = ("The real Mary Mallon was linked to 51+ typhoid cases and was "
            "eventually isolated on North Brother Island, where she spent "
            "nearly 26 years. Her case still shapes debates about quarantine "
            "and personal freedom today.")
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "mary", stars, takeaways, real)),
        title="Case Debrief", accent=T.PURPLE)


# ---------------------------------------------------------------------------
def build(manager):
    attempts = {"wrong": 0}
    pages = [
        {"speaker": "Dispatch",
         "text": "New York, 1906. In a summer rental at Oyster Bay, six of "
                 "eleven people in a wealthy family's household suddenly fall "
                 "ill with typhoid fever — a disease usually found in crowded, "
                 "dirty slums, not in the homes of the rich. The landlord "
                 "hires you to find out why, or he'll never rent the house "
                 "again.",
         "label": "Case 2 — The Healthy Carrier"},
        {"speaker": "The puzzle",
         "text": "Typhoid spreads through food and water fouled by the germ. "
                 "But this home has clean water and fine food. Stranger still, "
                 "you soon learn this is not the only outbreak — several "
                 "wealthy families across New York have suffered the same "
                 "thing over the past seven years.",
         "label": "Seven outbreaks, seven homes"},
        {"speaker": "Your mission",
         "text": "You are sanitary engineer George Soper. Somewhere in the "
                 "employment records of these seven households hides a single "
                 "invisible thread connecting them all. Build your line list, "
                 "and follow the people — not just the illness.",
         "label": "Objective: find the link"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(MaryTraceScene(manager, attempts)),
        title="The Healthy Carrier", accent=T.PURPLE)
