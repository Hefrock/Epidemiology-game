"""Title screen and case-selection map."""

import math
import pygame

from .engine import theme as T
from .engine import ui
from .engine import icons
from .engine.scene import Scene
from .engine.state import CASE_ORDER, CASE_TITLES
from .engine.screens import _draw_paper_texture

CASE_BLURB = {
    "cholera": "London, 1854. A killer haunts Soho and everyone blames the "
               "'bad air'. Map the deaths and find the true source.",
    "mary": "New York, 1906. Wealthy families keep falling ill with typhoid — "
            "yet no one seems sick. Trace the invisible carrier.",
    "scurvy": "At sea, 1747. Sailors' teeth fall out and wounds reopen. Run "
              "the first controlled trial to find the cure.",
}
CASE_SKILL = {
    "cholera": "Skill: Spot-mapping a source",
    "mary": "Skill: Contact tracing carriers",
    "scurvy": "Skill: Controlled experiments",
}
CASE_COLOR = {
    "cholera": T.CRIMSON,
    "mary": T.PURPLE,
    "scurvy": T.BLUE,
}


class TitleScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self._t = 0.0
        self.play_btn = ui.Button(
            (T.WIDTH // 2 - 150, 430, 300, 62), "Open the Case Files",
            self._play, color=T.ACCENT, size=24)
        self.quit_btn = ui.Button(
            (T.WIDTH // 2 - 90, 512, 180, 46), "Quit", self._quit,
            color=T.PAPER_DARK, text_color=T.INK_SOFT, size=20)

    def _play(self):
        self.go(CaseSelectScene(self.manager))

    def _quit(self):
        self.game.running = False

    def handle_event(self, event):
        self.play_btn.handle(event)
        self.quit_btn.handle(event)

    def update(self, dt):
        self._t += dt

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        # magnifying-glass motif
        cx, cy = T.WIDTH // 2, 210
        bob = math.sin(self._t * 1.6) * 6
        icons.draw_magnifier(surf, (cx, int(cy + bob)))

        title = ui.render_text("OUTBREAK!", 72, T.INK, "serif", bold=True)
        ui.blit_center(surf, title, (cx, 330))
        sub = ui.render_text("The Epidemiology Detective", 30, T.ACCENT_DARK,
                             "serif", italic=True)
        ui.blit_center(surf, sub, (cx, 384))

        stars = self.state.total_stars()
        if stars:
            icons.draw_star(surf, (cx - 130, 592), 12, color=T.GOLD)
            s = ui.render_text(f"{stars} detective stars earned", 20, T.GOLD,
                               bold=True)
            surf.blit(s, (cx - 112, 582))
        tag = ui.render_text(
            "Every mistake is a clue. Real detectives learn by being wrong.",
            19, T.INK_SOFT, italic=True)
        ui.blit_center(surf, tag, (cx, 640))

        self.play_btn.draw(surf)
        self.quit_btn.draw(surf)


class CaseSelectScene(Scene):
    allow_escape = True

    def __init__(self, manager):
        super().__init__(manager)
        self.cards = []
        self._build()
        self.back_btn = ui.Button((40, T.HEIGHT - 70, 130, 46), "« Back",
                                   self._back, color=T.PAPER_DARK,
                                   text_color=T.INK_SOFT, size=20)

    def on_escape(self):
        self._back()

    def _back(self):
        self.go(TitleScene(self.manager))

    def _build(self):
        self.cards = []
        card_w, card_h = 300, 340
        gap = 40
        total = len(CASE_ORDER) * card_w + (len(CASE_ORDER) - 1) * gap
        x0 = (T.WIDTH - total) // 2
        for i, cid in enumerate(CASE_ORDER):
            r = pygame.Rect(x0 + i * (card_w + gap), 190, card_w, card_h)
            self.cards.append((r, cid))

    def handle_event(self, event):
        self.back_btn.handle(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for r, cid in self.cards:
                if r.collidepoint(event.pos) and self.state.is_unlocked(cid):
                    self._open(cid)

    def _open(self, cid):
        from .cases import build_case
        self.state.current_case = cid
        self.go(build_case(self.manager, cid))

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("Case Files", 44, T.INK, "serif", bold=True),
                  (60, 70))
        surf.blit(ui.render_text(
            "Solve each case to unlock the next. Click a file to begin.",
            21, T.INK_SOFT, italic=True), (62, 132))

        mouse = pygame.mouse.get_pos()
        for i, (r, cid) in enumerate(self.cards):
            unlocked = self.state.is_unlocked(cid)
            stars = self.state.completed.get(cid, 0)
            hovered = r.collidepoint(mouse) and unlocked
            color = T.PANEL if unlocked else (214, 206, 190)
            line = CASE_COLOR[cid] if unlocked else T.PANEL_LINE
            rr = r.inflate(10, 10) if hovered else r
            ui.draw_panel(surf, rr, color=color, line=line, radius=16,
                          width=0)
            # header band
            pygame.draw.rect(surf, CASE_COLOR[cid] if unlocked else
                             (180, 172, 158), (rr.x, rr.y, rr.w, 66),
                             border_top_left_radius=16,
                             border_top_right_radius=16)
            num = ui.render_text(f"CASE {i + 1}", 20, (255, 255, 255),
                                 bold=True)
            surf.blit(num, (rr.x + 20, rr.y + 20))

            title = CASE_TITLES[cid]
            ui.draw_paragraph(surf, title, (rr.x + 20, rr.y + 82), rr.w - 40,
                              size=25, kind="serif", bold=True, color=T.INK)
            if unlocked:
                ui.draw_paragraph(surf, CASE_BLURB[cid],
                                  (rr.x + 20, rr.y + 150), rr.w - 40, size=17,
                                  color=T.INK_SOFT, line_spacing=5)
                surf.blit(ui.render_text(CASE_SKILL[cid], 15, CASE_COLOR[cid],
                                         bold=True),
                          (rr.x + 20, rr.bottom - 66))
                # stars
                for si in range(3):
                    icons.draw_star(surf, (rr.x + 34 + si * 34, rr.bottom - 30),
                                    13, filled=si < stars,
                                    color=T.GOLD if si < stars
                                    else (206, 198, 182))
            else:
                icons.draw_padlock(surf, (rr.centerx, rr.centery + 20), 40)
                ui.blit_center(surf, ui.render_text("Locked", 22,
                               T.INK_SOFT, bold=True),
                               (rr.centerx, rr.centery + 60))
                ui.blit_center(surf, ui.render_text(
                    "Solve the previous case", 16, T.INK_SOFT, italic=True),
                    (rr.centerx, rr.centery + 88))
        self.back_btn.draw(surf)


