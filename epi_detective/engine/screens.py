"""Reusable composite screens shared by every case.

* ``StoryScene``    – paged narrative / briefing / debrief with a typewriter.
* ``DecisionScene`` – the heart of the "failure teaches you something" loop:
  a question whose wrong answers reveal a genuine epidemiological lesson and
  invite the player to reconsider, rather than ending the game.
"""

import pygame
from . import theme as T
from . import ui
from .scene import Scene


class StoryScene(Scene):
    """Show a list of narrative pages, then call ``on_done``.

    Each page is a dict: ``{"speaker": str|None, "text": str,
    "art": callable(surf, rect)|None, "label": str|None}``.
    """

    def __init__(self, manager, pages, on_done, *, title=None,
                 accent=T.ACCENT):
        super().__init__(manager)
        self.pages = pages
        self.on_done = on_done
        self.title = title
        self.accent = accent
        self.index = 0
        self._chars = 0.0
        self._full = False
        self._done = False
        self.next_btn = ui.Button((T.WIDTH - 250, T.HEIGHT - 88, 200, 54),
                                   "Continue  »", self._advance, color=accent)
        self.skip_btn = ui.Button((50, T.HEIGHT - 82, 130, 44), "Skip »",
                                   self._skip, color=T.PAPER_DARK,
                                   text_color=T.INK_SOFT, size=18)

    # -- interaction -----------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_RETURN, pygame.K_SPACE):
            self._advance()
        self.next_btn.handle(event)
        self.skip_btn.handle(event)

    def _cur(self):
        # Clamp so we never index past the end while a scene-switch fade is
        # still drawing this (now-finished) StoryScene.
        return self.pages[min(self.index, len(self.pages) - 1)]

    def _advance(self):
        if self._done:
            return
        if not self._full:
            self._full = True
            self._chars = 1e9
            return
        if self.index >= len(self.pages) - 1:
            # last page: finish without advancing the index out of range
            self._done = True
            self.on_done()
            return
        self.index += 1
        self._chars = 0.0
        self._full = False

    def _skip(self):
        if self._done:
            return
        self._done = True
        self.on_done()

    def update(self, dt):
        if not self._full:
            self._chars += dt * 55
            if self._chars >= len(self._cur()["text"]):
                self._full = True

    # -- drawing ---------------------------------------------------------
    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        page = self._cur()

        # optional art region on the right
        text_w = T.WIDTH - 140
        art = page.get("art")
        if art:
            art_rect = pygame.Rect(T.WIDTH - 430, 150, 360, 360)
            ui.draw_panel(surf, art_rect, color=T.PANEL, radius=16)
            art(surf, art_rect.inflate(-24, -24))
            text_w = art_rect.x - 110

        # title banner
        y = 70
        if self.title:
            surf.blit(ui.render_text(self.title, 34, self.accent, "serif",
                                     bold=True), (70, y))
            pygame.draw.line(surf, self.accent, (72, y + 50),
                             (72 + 220, y + 50), 3)
            y += 90

        # speaker chip
        speaker = page.get("speaker")
        if speaker:
            chip = ui.render_text(speaker, 20, (255, 255, 255), bold=True)
            cw = chip.get_width() + 32
            pygame.draw.rect(surf, self.accent, (70, y, cw, 38),
                             border_radius=19)
            surf.blit(chip, (86, y + 8))
            y += 58

        # body text (typewriter) — clipped so it never bleeds over footer/buttons
        footer_y = T.HEIGHT - 118
        shown = page["text"] if self._full else page["text"][:int(self._chars)]
        clip = surf.get_clip()
        surf.set_clip(pygame.Rect(0, 0, T.WIDTH, footer_y - 6))
        ui.draw_paragraph(surf, shown, (72, y), text_w - 40, size=24,
                          color=T.INK, kind="serif", line_spacing=18)
        surf.set_clip(clip)

        # footer — placed above the button row to avoid overlapping Skip/Continue
        label = page.get("label")
        if label:
            surf.blit(ui.render_text(label, 17, T.INK_SOFT, italic=True),
                      (72, footer_y))
        prog = f"{self.index + 1} / {len(self.pages)}"
        surf.blit(ui.render_text(prog, 17, T.INK_SOFT),
                  (T.WIDTH - 180, footer_y))
        self.next_btn.label = ("Continue  »" if self.index < len(self.pages) - 1
                               else "Begin  »")
        self.next_btn.draw(surf)
        if self.index < len(self.pages) - 1:
            self.skip_btn.draw(surf)


class DecisionScene(Scene):
    """A hypothesis / decision point that teaches through wrong answers.

    ``options`` is a list of dicts::

        {"text": str,
         "correct": bool,
         "feedback": str,      # the lesson shown after choosing
         "lesson": str|None}   # optional short "you learned…" tag

    The player keeps their reasoning until they pick a correct option. Fewer
    wrong attempts -> more stars, but every wrong pick still teaches.
    """

    def __init__(self, manager, *, prompt, options, on_solved, subtitle=None,
                 title="Make Your Call", accent=T.ACCENT, art=None,
                 attempts_holder=None):
        super().__init__(manager)
        self.prompt = prompt
        self.subtitle = subtitle
        self.title = title
        self.accent = accent
        self.options = options
        self.on_solved = on_solved
        self.art = art
        self.attempts_holder = attempts_holder  # dict with 'wrong' key
        self.selected = None
        self.feedback = None
        self.solved = False
        self._buttons = []
        self._layout()
        self.cont_btn = ui.Button((T.WIDTH // 2 - 110, T.HEIGHT - 78, 220, 52),
                                   "Continue  »", self._finish, color=T.GREEN)

    def _layout(self):
        self._buttons = []
        top = 268
        col_w = T.WIDTH - 160
        for i, opt in enumerate(self.options):
            r = pygame.Rect(80, top + i * 78, col_w, 64)
            self._buttons.append((r, opt))

    def handle_event(self, event):
        if self.solved:
            self.cont_btn.handle(event)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for r, opt in self._buttons:
                if r.collidepoint(event.pos):
                    self._choose(opt)

    def _choose(self, opt):
        self.selected = opt
        self.feedback = opt
        if opt["correct"]:
            self.solved = True
        else:
            if self.attempts_holder is not None:
                self.attempts_holder["wrong"] = \
                    self.attempts_holder.get("wrong", 0) + 1

    def _finish(self):
        self.on_solved()

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text(self.title, 32, self.accent, "serif",
                                 bold=True), (80, 54))
        clip = surf.get_clip()
        surf.set_clip(pygame.Rect(0, 0, T.WIDTH, 260))
        y = ui.draw_paragraph(surf, self.prompt, (80, 108), T.WIDTH - 160,
                              size=24, kind="serif", color=T.INK,
                              line_spacing=7)
        if self.subtitle:
            ui.draw_paragraph(surf, self.subtitle, (80, y + 6),
                              T.WIDTH - 160, size=19, color=T.INK_SOFT,
                              italic=True)
        surf.set_clip(clip)

        # uniform font size across all options eliminates length-based bias
        osize = 21
        for r, opt in self._buttons:
            while osize > 14 and T.font(osize).size(opt["text"])[0] > r.w - 90:
                osize -= 1

        mouse = pygame.mouse.get_pos()
        for r, opt in self._buttons:
            chosen = opt is self.selected
            if self.solved and opt["correct"]:
                col, line = T.GREEN_SOFT, T.GREEN
            elif chosen and not opt["correct"]:
                col, line = T.CRIMSON_SOFT, T.CRIMSON
            elif r.collidepoint(mouse) and not self.solved:
                col, line = T.ACCENT_SOFT, self.accent
            else:
                col, line = T.PANEL, T.PANEL_LINE
            ui.draw_panel(surf, r, color=col, line=line, radius=10,
                          shadow=False)
            img = ui.render_text(opt["text"], osize, T.INK)
            surf.blit(img, (r.x + 22, r.centery - img.get_height() // 2))
            mx, my = r.right - 34, r.centery
            if self.solved and opt["correct"]:
                pygame.draw.lines(surf, T.GREEN, False,
                                  [(mx - 10, my), (mx - 3, my + 8),
                                   (mx + 11, my - 9)], 4)
            elif chosen and not opt["correct"]:
                pygame.draw.line(surf, T.CRIMSON, (mx - 9, my - 9),
                                 (mx + 9, my + 9), 4)
                pygame.draw.line(surf, T.CRIMSON, (mx + 9, my - 9),
                                 (mx - 9, my + 9), 4)

        # feedback panel — always fits on screen; continue button pinned to bottom
        if self.feedback:
            fr_top = self._buttons[-1][0].bottom + 12
            fr_w   = T.WIDTH - 160
            good   = self.feedback["correct"]
            accent = T.GREEN if good else T.CRIMSON

            fnt        = T.font(17)
            body_lines = ui.wrap_text(self.feedback["feedback"], fnt, fr_w - 56)
            body_h     = len(body_lines) * (fnt.get_height() + 5) + 8
            # leave room for continue button on correct answers
            max_bottom = (T.HEIGHT - 72) if good else (T.HEIGHT - 10)
            fr_h = min(max(80, 42 + body_h), max_bottom - fr_top)

            fr = pygame.Rect(80, fr_top, fr_w, fr_h)
            ui.draw_panel(surf, fr, color=T.PANEL, line=accent, radius=12)
            pygame.draw.rect(surf, accent, (fr.x, fr.y, 8, fr.h),
                             border_top_left_radius=12,
                             border_bottom_left_radius=12)
            head = "Case cracked!" if good else "Not quite — but look closer…"
            surf.blit(ui.render_text(head, 20, accent, bold=True),
                      (fr.x + 26, fr.y + 12))
            clip = surf.get_clip()
            surf.set_clip(pygame.Rect(fr.x + 8, fr.y + 40,
                                      fr.w - 16, fr.h - 44))
            ui.draw_paragraph(surf, self.feedback["feedback"],
                              (fr.x + 26, fr.y + 42), fr_w - 56, size=17,
                              color=T.INK_SOFT)
            surf.set_clip(clip)
            if good:
                self.cont_btn.rect.topleft = (T.WIDTH // 2 - 110, T.HEIGHT - 68)
                self.cont_btn.draw(surf)


# ---------------------------------------------------------------------------
# shared subtle background texture
# ---------------------------------------------------------------------------
def _draw_paper_texture(surf):
    # faint horizontal rule lines like a field notebook
    for y in range(120, T.HEIGHT, 46):
        pygame.draw.line(surf, T.PAPER_DARK, (0, y), (T.WIDTH, y), 1)
    # left margin line — kept narrow so content at x≥70 sits clearly to the right
    pygame.draw.line(surf, T.CRIMSON_SOFT, (52, 0), (52, T.HEIGHT), 2)
