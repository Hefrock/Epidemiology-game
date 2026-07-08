"""Reusable drawing helpers and lightweight UI widgets.

These are deliberately dependency-free (pure pygame) so cases can compose rich
screens quickly: panels, buttons, wrapped text, and a "clue card" primitive.
"""

import pygame
from . import theme as T


# ---------------------------------------------------------------------------
# Primitive drawing helpers
# ---------------------------------------------------------------------------
def draw_panel(surf, rect, color=T.PANEL, line=T.PANEL_LINE, radius=14,
               width=0, shadow=True):
    """Draw a rounded card with an optional soft drop shadow."""
    rect = pygame.Rect(rect)
    if shadow:
        sh = pygame.Surface((rect.w + 16, rect.h + 16), pygame.SRCALPHA)
        pygame.draw.rect(sh, T.SHADOW, (8, 12, rect.w, rect.h),
                         border_radius=radius)
        surf.blit(sh, (rect.x - 8, rect.y - 8))
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if line:
        pygame.draw.rect(surf, line, rect, width=2, border_radius=radius)
    return rect


def render_text(text, size=22, color=T.INK, kind="sans", bold=False,
                italic=False):
    return T.font(size, kind, bold, italic).render(text, True, color)


def wrap_text(text, fnt, max_width):
    """Wrap a paragraph to ``max_width`` pixels, honouring explicit newlines."""
    lines = []
    for paragraph in text.split("\n"):
        if paragraph == "":
            lines.append("")
            continue
        words = paragraph.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else cur + " " + w
            if fnt.size(trial)[0] <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_paragraph(surf, text, pos, max_width, size=22, color=T.INK,
                   kind="sans", bold=False, italic=False, line_spacing=6,
                   align="left"):
    """Draw wrapped text; returns the y coordinate just below the block."""
    fnt = T.font(size, kind, bold, italic)
    x, y = pos
    for line in wrap_text(text, fnt, max_width):
        if line == "":
            y += fnt.get_height() // 2 + line_spacing
            continue
        img = fnt.render(line, True, color)
        if align == "center":
            surf.blit(img, (x + (max_width - img.get_width()) // 2, y))
        elif align == "right":
            surf.blit(img, (x + max_width - img.get_width(), y))
        else:
            surf.blit(img, (x, y))
        y += fnt.get_height() + line_spacing
    return y


def blit_center(surf, img, center):
    r = img.get_rect(center=center)
    surf.blit(img, r)
    return r


# ---------------------------------------------------------------------------
# Button
# ---------------------------------------------------------------------------
class Button:
    def __init__(self, rect, label, on_click=None, *, color=T.ACCENT,
                 text_color=(255, 255, 255), size=22, kind="sans",
                 icon=None, enabled=True, bold=True):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.on_click = on_click
        self.color = color
        self.text_color = text_color
        self.size = size
        self.kind = kind
        self.icon = icon
        self.enabled = enabled
        self.bold = bold
        self._hover = False

    def handle(self, event):
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self._hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()
                return True
        return False

    def draw(self, surf):
        if not self.enabled:
            base = (196, 190, 178)
        elif self._hover:
            base = _lighten(self.color, 18)
        else:
            base = self.color
        # subtle shadow
        sh = pygame.Surface((self.rect.w + 10, self.rect.h + 10),
                            pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, 45), (5, 7, self.rect.w, self.rect.h),
                         border_radius=12)
        surf.blit(sh, (self.rect.x - 5, self.rect.y - 5))
        pygame.draw.rect(surf, base, self.rect, border_radius=12)
        pygame.draw.rect(surf, _darken(base, 22), self.rect, width=2,
                         border_radius=12)
        label = self.label if not self.icon else f"{self.icon}  {self.label}"
        img = render_text(label, self.size,
                          self.text_color if self.enabled else (110, 104, 92),
                          self.kind, bold=self.bold)
        blit_center(surf, img, self.rect.center)


def _lighten(c, amt):
    return tuple(min(255, ch + amt) for ch in c[:3])


def _darken(c, amt):
    return tuple(max(0, ch - amt) for ch in c[:3])


# ---------------------------------------------------------------------------
# Reusable "clue card" – appears when the player discovers evidence
# ---------------------------------------------------------------------------
def draw_clue_card(surf, rect, title, body, *, accent=T.GOLD, found=True):
    rect = pygame.Rect(rect)
    draw_panel(surf, rect, color=T.PANEL, radius=12)
    pygame.draw.rect(surf, accent, (rect.x, rect.y, 8, rect.h),
                     border_top_left_radius=12, border_bottom_left_radius=12)
    tx = rect.x + 24
    ty = rect.y + 14
    icon = "»" if found else "?"
    ic = render_text(icon, 24, accent, bold=True)
    surf.blit(ic, (tx, ty))
    surf.blit(render_text(title, 22, T.INK, bold=True), (tx + 34, ty + 2))
    draw_paragraph(surf, body, (tx, ty + 40), rect.w - 48, size=18,
                   color=T.INK_SOFT)
