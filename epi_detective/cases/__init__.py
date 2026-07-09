"""Case package: dispatch to individual case builders + shared result screen."""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine import icons
from ..engine.scene import Scene
from ..engine.screens import _draw_paper_texture


def build_case(manager, case_id):
    if case_id == "cholera":
        from . import cholera
        return cholera.build(manager)
    if case_id == "mary":
        from . import mary
        return mary.build(manager)
    if case_id == "scurvy":
        from . import scurvy
        return scurvy.build(manager)
    if case_id == "surat":
        from . import surat
        return surat.build(manager)
    if case_id == "wastewater":
        from . import wastewater
        return wastewater.build(manager)
    raise ValueError(case_id)


def stars_from_attempts(wrong):
    """Convert wrong-hypothesis count into a 1–3 star detective rating."""
    if wrong <= 0:
        return 3
    if wrong <= 2:
        return 2
    return 1


class CaseResultScene(Scene):
    """End-of-case screen: stars, epidemiologist's takeaway, next steps."""

    def __init__(self, manager, case_id, stars, takeaways, real_world):
        super().__init__(manager)
        self.case_id = case_id
        self.stars = stars
        self.takeaways = takeaways
        self.real_world = real_world
        self.state.complete_case(case_id, stars)
        self._t = 0.0
        self.menu_btn = ui.Button((T.WIDTH // 2 - 240, T.HEIGHT - 82, 220, 50),
                                   "« Case Files", self._menu,
                                   color=T.PAPER_DARK, text_color=T.INK_SOFT)
        self.next_btn = ui.Button((T.WIDTH // 2 + 20, T.HEIGHT - 82, 220, 50),
                                   "Next Case  »", self._next, color=T.ACCENT)
        from ..engine.state import CASE_ORDER
        idx = CASE_ORDER.index(case_id)
        self._next_id = (CASE_ORDER[idx + 1]
                         if idx + 1 < len(CASE_ORDER) else None)
        self.next_btn.enabled = self._next_id is not None

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _next(self):
        if self._next_id:
            self.state.current_case = self._next_id
            self.go(build_case(self.manager, self._next_id))

    def handle_event(self, event):
        self.menu_btn.handle(event)
        self.next_btn.handle(event)

    def update(self, dt):
        self._t += dt

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        cx = T.WIDTH // 2
        ui.blit_center(surf, ui.render_text("Case Closed", 42, T.INK, "serif",
                       bold=True), (cx, 50))

        # animated stars
        for i in range(3):
            appear = self._t > 0.4 + i * 0.35
            filled = i < self.stars and appear
            col = T.GOLD if filled else (208, 200, 184)
            size = 28 if appear else 22
            icons.draw_star(surf, (cx - 76 + i * 76, 108), size,
                            filled=filled, color=col)

        rating = {3: "Master Epidemiologist!", 2: "Sharp Investigator",
                  1: "Case solved — keep sharpening those instincts"}[self.stars]
        ui.blit_center(surf, ui.render_text(rating, 23, T.ACCENT_DARK, bold=True),
                       (cx, 166))

        # takeaways card — tall enough for multi-line entries (e.g. Case 5)
        tr = pygame.Rect(80, 196, T.WIDTH - 160, 234)
        ui.draw_panel(surf, tr, color=T.PANEL, line=T.ACCENT, radius=14)
        surf.blit(ui.render_text("What you learned", 21, T.ACCENT_DARK,
                  bold=True), (tr.x + 24, tr.y + 14))
        clip = surf.get_clip()
        surf.set_clip(pygame.Rect(tr.x + 4, tr.y + 44, tr.w - 8, tr.h - 48))
        y = tr.y + 46
        for t in self.takeaways:
            surf.blit(ui.render_text("•", 19, T.GOLD, bold=True),
                      (tr.x + 26, y))
            y = ui.draw_paragraph(surf, t, (tr.x + 48, y), tr.w - 90, size=18,
                                  color=T.INK) + 4
        surf.set_clip(clip)

        # real-world card
        rr = pygame.Rect(80, 438, T.WIDTH - 160, 196)
        ui.draw_panel(surf, rr, color=(244, 238, 224), line=T.GOLD, radius=14)
        surf.blit(ui.render_text("In real life…", 21, T.GOLD, bold=True),
                  (rr.x + 24, rr.y + 12))
        clip = surf.get_clip()
        surf.set_clip(pygame.Rect(rr.x + 4, rr.y + 44, rr.w - 8, rr.h - 48))
        ui.draw_paragraph(surf, self.real_world, (rr.x + 24, rr.y + 46),
                          rr.w - 48, size=17, color=T.INK_SOFT)
        surf.set_clip(clip)

        self.menu_btn.draw(surf)
        self.next_btn.draw(surf)
