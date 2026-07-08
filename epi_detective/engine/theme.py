"""Central visual theme: colours, fonts and layout constants.

Everything the game draws pulls its palette and typography from here so the
whole experience reads as one consistent, "field-notebook" detective aesthetic.
"""

import pygame

# ---------------------------------------------------------------------------
# Screen / layout
# ---------------------------------------------------------------------------
WIDTH = 1100
HEIGHT = 720
FPS = 60

# ---------------------------------------------------------------------------
# Palette  (a warm "case-file / aged paper" scheme with an investigative teal)
# ---------------------------------------------------------------------------
INK = (33, 37, 43)          # near-black body text
INK_SOFT = (74, 82, 92)     # secondary text
PAPER = (238, 230, 214)     # aged paper background
PAPER_DARK = (222, 212, 191)
PANEL = (250, 245, 234)     # lighter card surface
PANEL_LINE = (206, 194, 170)

ACCENT = (30, 122, 138)     # investigative teal (buttons, highlights)
ACCENT_DARK = (22, 92, 104)
ACCENT_SOFT = (196, 224, 226)

GOLD = (196, 142, 44)       # "clue found" / rating gold
CRIMSON = (176, 58, 52)     # deaths / danger / wrong
CRIMSON_SOFT = (224, 176, 172)
GREEN = (70, 132, 78)       # correct / recovered / healthy
GREEN_SOFT = (188, 214, 188)
BLUE = (58, 96, 150)        # water / evidence
PURPLE = (108, 78, 140)

SHADOW = (0, 0, 0, 55)

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
_font_cache = {}

# Preferred families in descending order; falls back to pygame's built-in font.
_SERIF = "georgia,times new roman,dejavuserif,serif"
_SANS = "verdana,dejavusans,arial,sans"
_MONO = "couriernew,dejavusansmono,monospace"


def font(size, kind="sans", bold=False, italic=False):
    """Return a cached font. ``kind`` is 'sans', 'serif' or 'mono'."""
    key = (size, kind, bold, italic)
    if key not in _font_cache:
        family = {"sans": _SANS, "serif": _SERIF, "mono": _MONO}[kind]
        try:
            f = pygame.font.SysFont(family, size, bold=bold, italic=italic)
        except Exception:
            f = pygame.font.Font(None, size)
        _font_cache[key] = f
    return _font_cache[key]
