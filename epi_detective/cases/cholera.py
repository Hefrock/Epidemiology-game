"""Case 1 — The Broad Street Pump (1854 London cholera outbreak).

Teaching goals:
* A line-list of victims hides the pattern; *mapping* the deaths reveals a
  cluster — the birth of spot-mapping / field epidemiology.
* The Broad Street pump sits at the centre of the cluster.
* Two "natural experiments" clinch the waterborne theory over 'bad air':
  the brewery workers (drank beer, spared) and the workhouse (own well, spared).
"""

import random
import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine import icons
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

# Map viewport
MAP = pygame.Rect(60, 150, 660, 500)

# Water pumps: (name, x, y, is_source)
PUMPS = [
    ("Broad St", 360, 360, True),
    ("Warwick St", 150, 250, False),
    ("Rupert St", 235, 545, False),
    ("Dean St", 560, 240, False),
    ("Marlborough St", 585, 505, False),
    ("Crown St", 470, 600, False),
]

# Special buildings that reveal 'natural experiment' clues.
BUILDINGS = [
    ("brewery", "Lion Brewery", 415, 320, T.GOLD,
     "The 70 brewery workers are all healthy. The foreman says they drink "
     "the brewery's own beer and well water — never the Broad Street pump. "
     "Not one has fallen ill."),
    ("workhouse", "Poland St Workhouse", 300, 250, T.BLUE,
     "535 poor residents live here, packed together — yet only 5 have died. "
     "The workhouse has its OWN private well and never uses the Broad St pump."),
]


def _generate_deaths():
    rng = random.Random(1854)
    deaths = []
    sx, sy, _ = PUMPS[0][1], PUMPS[0][2], True
    # tight cluster around Broad Street
    for _ in range(78):
        ang = rng.uniform(0, 6.283)
        dist = abs(rng.gauss(0, 55))
        x = sx + dist * pygame.math.Vector2(1, 0).rotate_rad(ang).x
        y = sy + dist * pygame.math.Vector2(1, 0).rotate_rad(ang).y
        x = max(MAP.x + 15, min(MAP.right - 15, x))
        y = max(MAP.y + 15, min(MAP.bottom - 15, y))
        deaths.append((x, y))
    # a few scattered deaths (people who fetched Broad St water from afar)
    for _ in range(8):
        deaths.append((rng.uniform(MAP.x + 30, MAP.right - 30),
                       rng.uniform(MAP.y + 30, MAP.bottom - 30)))
    return deaths


DEATHS = _generate_deaths()


# ---------------------------------------------------------------------------
# Map decoration helpers
# ---------------------------------------------------------------------------
def _draw_map_legend(surf, map_rect):
    """Small legend panel in the bottom-left corner of the map."""
    lx = map_rect.x + 8
    ly = map_rect.bottom - 74
    bg_r = pygame.Rect(lx - 5, ly - 5, 116, 70)
    pygame.draw.rect(surf, (246, 240, 228), bg_r, border_radius=6)
    pygame.draw.rect(surf, T.PANEL_LINE, bg_r, 1, border_radius=6)
    # death bar
    pygame.draw.rect(surf, T.INK, (lx + 2, ly + 4, 4, 14))
    pygame.draw.rect(surf, T.CRIMSON, (lx + 2, ly + 4, 4, 4))
    surf.blit(ui.render_text("Death", 12, T.INK), (lx + 14, ly + 4))
    # pump circle
    pygame.draw.circle(surf, T.BLUE, (lx + 6, ly + 34), 7)
    ui.blit_center(surf, ui.render_text("P", 9, (255, 255, 255), bold=True),
                   (lx + 6, ly + 34))
    surf.blit(ui.render_text("Pump", 12, T.INK), (lx + 16, ly + 28))
    # building square
    pygame.draw.rect(surf, T.GOLD, (lx + 2, ly + 50, 12, 12), border_radius=2)
    surf.blit(ui.render_text("Building", 12, T.INK), (lx + 16, ly + 50))


def _draw_compass(surf, center):
    """Small N-pointing compass rose."""
    cx, cy = center
    pygame.draw.circle(surf, (248, 242, 228), (cx, cy), 16)
    pygame.draw.circle(surf, T.PANEL_LINE, (cx, cy), 16, 1)
    pygame.draw.polygon(surf, T.INK,
                        [(cx, cy - 11), (cx - 5, cy + 5), (cx + 5, cy + 5)])
    n_img = ui.render_text("N", 11, T.INK, bold=True)
    surf.blit(n_img, (cx - n_img.get_width() // 2, cy - 26))


class CholeraMapScene(Scene):
    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.map_view = False          # start on the useless "list view"
        self.investigated = set()      # pump indices clicked
        self.buildings_found = set()
        self.readout = ("Tip: The coroner handed you a LIST of the dead. "
                        "Switch to MAP view to plot each death where it "
                        "happened — patterns hide in lists.")
        self.source_found = False
        self.toggle_btn = ui.Button((T.WIDTH - 340, 150, 300, 50),
                                     "Switch to MAP view", self._toggle,
                                     color=T.ACCENT)
        self.done_btn = ui.Button((T.WIDTH - 340, T.HEIGHT - 90, 300, 54),
                                   "Name the source  »", self._finish,
                                   color=T.GREEN, enabled=False)
        self.back_btn = ui.Button((40, T.HEIGHT - 68, 120, 42), "« Menu",
                                   self._menu, color=T.PAPER_DARK,
                                   text_color=T.INK_SOFT, size=18)
        # Pre-built cluster heatmap for Broad St pump area
        _hm = pygame.Surface((200, 200), pygame.SRCALPHA)
        for _r, _a in [(95, 18), (70, 30), (50, 45), (30, 60)]:
            pygame.draw.circle(_hm, (176, 58, 52, _a), (100, 100), _r)
        self._heatmap = _hm

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _toggle(self):
        self.map_view = not self.map_view
        self.toggle_btn.label = ("Switch to LIST view" if self.map_view
                                 else "Switch to MAP view")
        if self.map_view:
            self.readout = ("Now you can SEE it. The deaths pile up around one "
                            "spot. Click each blue pump to measure how many "
                            "deaths cluster near it.")

    def _finish(self):
        self.go(_decision_scene(self.manager, self.attempts))

    def handle_event(self, event):
        self.toggle_btn.handle(event)
        self.done_btn.handle(event)
        self.back_btn.handle(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 \
                and self.map_view:
            self._click_map(event.pos)

    def _click_map(self, pos):
        # buildings first (smaller targets)
        for key, name, x, y, col, text in BUILDINGS:
            if pygame.Vector2(pos).distance_to((x, y)) < 22:
                self.buildings_found.add(key)
                self.readout = f"» {name}:  {text}"
                return
        for i, (name, x, y, is_src) in enumerate(PUMPS):
            if pygame.Vector2(pos).distance_to((x, y)) < 24:
                self.investigated.add(i)
                near = sum(1 for dx, dy in DEATHS
                           if pygame.Vector2(dx, dy).distance_to((x, y)) < 90)
                if is_src:
                    self.source_found = True
                    self.done_btn.enabled = True
                    self.readout = (
                        f"» {name} pump:  {near} deaths within a short walk — "
                        f"far more than any other pump. Almost every victim "
                        f"drew water HERE. You've found the eye of the storm.")
                else:
                    self.readout = (
                        f"{name} pump:  only {near} deaths nearby. The dead "
                        f"here mostly walked to a DIFFERENT pump. Keep looking.")
                return

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("Soho, London — September 1854", 30, T.INK,
                  "serif", bold=True), (60, 70))
        surf.blit(ui.render_text(
            "Find the source of the outbreak.", 20, T.INK_SOFT, italic=True),
            (62, 112))

        # map panel
        ui.draw_panel(surf, MAP.inflate(24, 24), color=(228, 220, 202),
                      line=T.PANEL_LINE, radius=12)
        if self.map_view:
            self._draw_map(surf)
        else:
            self._draw_list(surf)

        self._draw_sidebar(surf)
        self.toggle_btn.draw(surf)
        self.back_btn.draw(surf)
        if self.source_found:
            self.done_btn.draw(surf)

    # -- views -----------------------------------------------------------
    def _draw_list(self, surf):
        clip = surf.get_clip()
        surf.set_clip(MAP)

        # Crimson header band
        pygame.draw.rect(surf, T.CRIMSON, (MAP.x, MAP.y, MAP.w, 34))
        surf.blit(ui.render_text("CORONER'S REGISTER — SOHO DISTRICT, SEPT. 1854",
                                 15, (255, 245, 235), "mono", bold=True),
                  (MAP.x + 14, MAP.y + 8))

        names = ["Lewis, F.", "Eley, S.", "Waterstone, J.", "Grant, M.",
                 "Cook, A.", "Pearce, T.", "Snow, R.", "Abbott, W.",
                 "Green, H.", "Nunn, P.", "Marsh, E.", "Dodd, L."]
        rng = random.Random(7)
        y = MAP.y + 44
        ROW_H = 22
        for i in range(30):
            if i % 2 == 0:
                pygame.draw.rect(surf, (228, 220, 202),
                                 (MAP.x, y - 2, MAP.w, ROW_H))
            nm = rng.choice(names)
            addr = (f"{rng.randint(1, 60)} "
                    f"{rng.choice(['Broad','Berwick','Poland','Cambridge','Silver'])} St")
            row = f"{i+1:2d}.  {nm:<16}  {addr:<18}  cholera"
            surf.blit(ui.render_text(row, 15, T.INK, "mono"),
                      (MAP.x + 14, y))
            y += ROW_H

        surf.set_clip(clip)

        # Hint floats below the map, with a background so it's always legible
        hint = ui.render_text("…just names and addresses. Can you find a pattern?",
                              17, T.INK_SOFT, italic=True)
        hint_y = MAP.bottom - 26
        pygame.draw.rect(surf, (228, 220, 202),
                         (MAP.x + 4, hint_y - 4,
                          MAP.w - 8, hint.get_height() + 8),
                         border_radius=4)
        surf.blit(hint, (MAP.x + 14, hint_y))

    def _draw_map(self, surf):
        clip = surf.get_clip()
        surf.set_clip(MAP)

        # Aged parchment map base
        pygame.draw.rect(surf, (234, 226, 210), MAP)

        # City blocks fill the space between streets
        _BLK = (244, 238, 224)
        _ST = (208, 200, 183)
        for gx in range(MAP.x, MAP.right, 66):
            for gy in range(MAP.y, MAP.bottom, 72):
                br = pygame.Rect(gx + 4, gy + 4, 62, 68).clip(MAP)
                if br.width > 0 and br.height > 0:
                    pygame.draw.rect(surf, _BLK, br)

        # Narrow street lines over blocks
        for gx in range(MAP.x, MAP.right, 66):
            pygame.draw.line(surf, _ST, (gx, MAP.y), (gx, MAP.bottom), 4)
        for gy in range(MAP.y, MAP.bottom, 72):
            pygame.draw.line(surf, _ST, (MAP.x, gy), (MAP.right, gy), 4)

        # Soft heatmap centred on Broad St pump (shown once source identified)
        if self.source_found:
            sx, sy = PUMPS[0][1], PUMPS[0][2]
            surf.blit(self._heatmap, (sx - 100, sy - 100))

        # Deaths — Snow's stacked black bars with crimson tops
        for x, y in DEATHS:
            pygame.draw.rect(surf, T.INK, (int(x) - 2, int(y) - 13, 4, 14))
            pygame.draw.rect(surf, T.CRIMSON, (int(x) - 2, int(y) - 13, 4, 4))

        # Special buildings — labels always visible (grayed until clicked)
        _LBL = (248, 242, 232)
        for key, name, x, y, col, text in BUILDINGS:
            found = key in self.buildings_found
            fill = col if found else (165, 160, 152)
            pygame.draw.rect(surf, fill, (x - 16, y - 16, 32, 32),
                             border_radius=5)
            pygame.draw.rect(surf, T.INK, (x - 16, y - 16, 32, 32), 2,
                             border_radius=5)
            if key == "brewery":
                icons.draw_factory(surf, (x, y), 22)
            else:
                icons.draw_house(surf, (x, y), 22)
            nm_col = col if found else (118, 112, 105)
            nm = ui.render_text(name, 12, nm_col, bold=found)
            lx = max(MAP.x + 4,
                     min(MAP.right - nm.get_width() - 4,
                         x - nm.get_width() // 2))
            ly = min(MAP.bottom - 18, y + 21)
            pygame.draw.rect(surf, _LBL,
                             (lx - 3, ly - 1,
                              nm.get_width() + 6, nm.get_height() + 2),
                             border_radius=2)
            surf.blit(nm, (lx, ly))

        # Pumps
        for i, (name, x, y, is_src) in enumerate(PUMPS):
            done = i in self.investigated
            base = T.CRIMSON if (is_src and done) else T.BLUE
            lighter = tuple(min(255, c + 55) for c in base)
            # Drop shadow
            pygame.draw.circle(surf, (55, 50, 42), (x + 2, y + 2), 15)
            # Body and rim
            pygame.draw.circle(surf, base, (x, y), 15)
            pygame.draw.circle(surf, lighter, (x, y), 15, 2)
            ui.blit_center(surf,
                           ui.render_text("P", 16, (255, 255, 255), bold=True),
                           (x, y))
            if is_src and done:
                pygame.draw.circle(surf, T.CRIMSON, (x, y), 90, 2)
            # Label with opaque background for legibility
            nm = ui.render_text(name, 13, T.INK, bold=True)
            lx = max(MAP.x + 4,
                     min(MAP.right - nm.get_width() - 4,
                         x - nm.get_width() // 2))
            ly = min(MAP.bottom - 18, y + 18)
            pygame.draw.rect(surf, _LBL,
                             (lx - 3, ly - 1,
                              nm.get_width() + 6, nm.get_height() + 2),
                             border_radius=2)
            surf.blit(nm, (lx, ly))

        _draw_map_legend(surf, MAP)
        _draw_compass(surf, (MAP.right - 30, MAP.y + 36))
        surf.set_clip(clip)

    def _draw_sidebar(self, surf):
        r = pygame.Rect(T.WIDTH - 356, 214, 316, 350)
        ui.draw_panel(surf, r, color=T.PANEL, line=T.ACCENT, radius=12)

        # Title with thin underline
        surf.blit(ui.render_text("Field Notebook", 21, T.ACCENT_DARK, bold=True),
                  (r.x + 18, r.y + 14))
        pygame.draw.line(surf, T.ACCENT_SOFT,
                         (r.x + 14, r.y + 42), (r.right - 14, r.y + 42), 1)

        # Readout
        ui.draw_paragraph(surf, self.readout, (r.x + 18, r.y + 52), r.w - 36,
                          size=18, color=T.INK)

        # Thin divider before checklist
        cy = r.bottom - 102
        pygame.draw.line(surf, T.PANEL_LINE,
                         (r.x + 14, cy - 8), (r.right - 14, cy - 8), 1)

        checks = [
            ("Plotted deaths on a map", self.map_view or self.source_found),
            ("Found the deadly pump", self.source_found),
            (f"Natural experiments ({len(self.buildings_found)}/2)",
             len(self.buildings_found) == 2),
        ]
        for label, done in checks:
            icons.draw_checkbox(surf, (r.x + 18, cy), 18, checked=done)
            col = T.GREEN if done else T.INK_SOFT
            surf.blit(ui.render_text(label, 16, col), (r.x + 44, cy))
            cy += 28


# ---------------------------------------------------------------------------
def _decision_scene(manager, attempts):
    options = [
        {"text": "'Bad air' (miasma) rising from the filthy streets",
         "correct": False,
         "feedback": "This was the popular theory in 1854 — but your MAP "
         "disproves it. Bad air would sicken people evenly across the "
         "neighbourhood. Instead the deaths form a tight ring around ONE "
         "pump, and stop where people use a different pump. Air doesn't "
         "behave like that. Water does."},
        {"text": "Contaminated water from the Broad Street pump",
         "correct": True,
         "feedback": "Exactly. The deaths cluster around the Broad Street "
         "pump; the brewery workers (who drank beer) and the workhouse (its "
         "own well) were spared even at the centre. The water is the common "
         "source."},
        {"text": "A curse or punishment on the poor of Soho",
         "correct": False,
         "feedback": "The workhouse held 535 of the poorest people right at "
         "the centre — yet almost none died, because they drank from their "
         "own well. Disease follows exposure, not moral judgement. Look at "
         "who was EXPOSED to the pump."},
    ]
    return DecisionScene(
        manager,
        title="Name the Source",
        prompt="You have mapped 86 deaths and inspected every pump. "
               "What is killing the people of Soho?",
        subtitle="Remember what the map showed you, and who was spared.",
        options=options,
        accent=T.CRIMSON,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_action_scene(manager, attempts)),
    )


def _action_scene(manager, attempts):
    options = [
        {"text": "Remove the handle from the Broad Street pump",
         "correct": True,
         "feedback": "You persuade the parish to take the pump handle away. "
         "People must use other wells. Within days, new cases collapse. "
         "One simple action, guided by evidence, ends the outbreak."},
        {"text": "Order everyone to burn fires to purify the 'bad air'",
         "correct": False,
         "feedback": "Fires fight the wrong enemy. The threat is in the "
         "water, not the air — burning fires would waste precious time while "
         "people keep drinking from the pump. Act on your evidence, not the "
         "old theory."},
        {"text": "Wait and gather several more months of data first",
         "correct": False,
         "feedback": "In an outbreak, waiting costs lives. You already have "
         "enough evidence to act. Epidemiologists act on the best current "
         "evidence AND keep studying — you can do both. Stop the deaths now."},
    ]
    return DecisionScene(
        manager,
        title="Take Action",
        prompt="You are certain the Broad Street pump is the source. "
               "As the investigator, what do you do RIGHT NOW?",
        subtitle="A good epidemiologist acts to protect people, then keeps "
                 "studying.",
        options=options,
        accent=T.CRIMSON,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts)),
    )


def _debrief(manager, attempts):
    pages = [
        {"speaker": "The Aftermath",
         "text": "With the pump handle gone, the Broad Street outbreak dies "
                 "out. Later, inspectors find the pump's well had been dug "
                 "just three feet from a leaking cesspit — waste water "
                 "from a sick infant's soiled nappies (diapers) had "
                 "seeped into London's drinking supply.",
         "label": "Case 1 — The Broad Street Pump"},
        {"speaker": "Why it mattered",
         "text": "You have just re-created the work of Dr. John Snow. By "
                 "MAPPING cases instead of trusting the popular 'bad air' "
                 "theory, he showed cholera spreads through contaminated "
                 "water. This is considered the birth of modern "
                 "epidemiology — the science of finding the source of "
                 "disease."},
        {"speaker": "Your detective toolkit",
         "text": "• A line-list hides patterns; a MAP reveals them.\n"
                 "• Compare the sick with those who were SPARED — the brewery "
                 "and workhouse were your natural experiments.\n"
                 "• Follow the exposure, not the popular assumption."},
    ]
    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "Spot-mapping cases can reveal a hidden common source.",
        "Groups that were spared (controls) are as informative as the sick.",
        "Evidence beats popular theory — even the famous 'miasma' idea.",
    ]
    real = ("John Snow removed the real Broad Street pump handle on 8 Sept "
            "1854. He is now called the father of field epidemiology, and a "
            "handle-less replica pump still stands in Soho today.")
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "cholera", stars, takeaways, real)),
        title="Case Debrief", accent=T.CRIMSON)


# ---------------------------------------------------------------------------
def build(manager):
    attempts = {"wrong": 0}
    pages = [
        {"speaker": "Dispatch",
         "text": "London, 1854. In three terrible days, over 120 people in "
                 "the Soho district have died of cholera — a disease that "
                 "empties the body of water until the heart stops. Panic "
                 "spreads faster than the sickness.",
         "label": "Case 1 — The Broad Street Pump"},
        {"speaker": "The popular theory",
         "text": "Everyone 'knows' the cause: miasma — poisonous BAD AIR "
                 "rising from the stinking gutters. Doctors, the newspapers, "
                 "the government all agree. But you are not so sure. If it "
                 "were the air, why do some streets suffer while others, "
                 "breathing the same air, are untouched?",
         "label": "The prevailing idea in 1854"},
        {"speaker": "Your mission",
         "text": "You are the investigating physician. Instead of guessing, "
                 "you will gather evidence: WHERE did each person die, and "
                 "what did they have in common? Grab your notebook. It's "
                 "time to map an outbreak.",
         "label": "Objective: find the source"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(CholeraMapScene(manager, attempts)),
        title="The Broad Street Pump", accent=T.CRIMSON)
