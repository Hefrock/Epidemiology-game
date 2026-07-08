"""Vector icon drawing — no font/emoji dependency, renders identically anywhere.

The default SDL font lacks emoji and many symbol glyphs (they render as tofu
boxes), so anything pictographic is drawn here with primitive shapes instead.
"""

import math
import pygame
from . import theme as T


def draw_star(surf, center, radius, *, filled=True, color=T.GOLD,
              line=None):
    """Draw a five-pointed star centred at ``center``."""
    cx, cy = center
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.42
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    if filled:
        edge = line or tuple(max(0, c - 40) for c in color[:3])
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, edge, pts, 2)
    else:
        pygame.draw.polygon(surf, color, pts, 3)


def draw_star_row(surf, center, count, total=3, *, radius=16, gap=8,
                  filled_color=T.GOLD, empty_color=(206, 198, 182)):
    """Draw ``total`` stars, the first ``count`` filled, centred horizontally."""
    cx, cy = center
    span = total * (radius * 2) + (total - 1) * gap
    x = cx - span / 2 + radius
    for i in range(total):
        if i < count:
            draw_star(surf, (x, cy), radius, filled=True, color=filled_color)
        else:
            draw_star(surf, (x, cy), radius, filled=False, color=empty_color)
        x += radius * 2 + gap


def draw_checkbox(surf, topleft, size, *, checked, color=T.GREEN,
                  box=T.INK_SOFT):
    x, y = topleft
    r = pygame.Rect(x, y, size, size)
    pygame.draw.rect(surf, (255, 255, 255), r, border_radius=4)
    pygame.draw.rect(surf, color if checked else box, r, 2, border_radius=4)
    if checked:
        pygame.draw.lines(surf, color, False,
                          [(x + size * 0.2, y + size * 0.55),
                           (x + size * 0.42, y + size * 0.78),
                           (x + size * 0.82, y + size * 0.24)], 3)
    return r


def draw_padlock(surf, center, size, color=T.INK_SOFT):
    cx, cy = center
    body = pygame.Rect(cx - size // 2, cy - size // 6, size, size * 0.75)
    pygame.draw.rect(surf, color, body, border_radius=4)
    # shackle
    pygame.draw.arc(surf, color,
                    (cx - size * 0.33, cy - size * 0.75,
                     size * 0.66, size * 0.8), 0.1, math.pi - 0.1, 4)
    pygame.draw.circle(surf, (255, 255, 255), (int(cx), int(cy + size * 0.18)),
                       max(2, size // 10))


def draw_house(surf, center, size, color=(255, 255, 255)):
    cx, cy = center
    s = size / 2
    pygame.draw.polygon(surf, color,
                        [(cx - s, cy - s * 0.1), (cx, cy - s), (cx + s,
                         cy - s * 0.1)])
    pygame.draw.rect(surf, color, (cx - s * 0.7, cy - s * 0.1, s * 1.4,
                     s * 1.0))


def draw_factory(surf, center, size, color=(255, 255, 255)):
    cx, cy = center
    s = size / 2
    base = pygame.Rect(cx - s, cy - s * 0.1, s * 2, s * 0.9)
    pygame.draw.rect(surf, color, base)
    # two chimneys / roofline teeth
    for i in range(3):
        x = cx - s + i * (s * 0.7)
        pygame.draw.polygon(surf, color,
                            [(x, cy - s * 0.1), (x, cy - s * 0.6),
                             (x + s * 0.6, cy - s * 0.1)])
    pygame.draw.rect(surf, color, (cx + s * 0.55, cy - s * 0.9, s * 0.3,
                     s * 0.8))


def draw_magnifier(surf, center, radius=74, color=T.ACCENT_DARK,
                   glass=T.ACCENT_SOFT):
    cx, cy = center
    pygame.draw.circle(surf, glass, (cx, cy), radius)
    pygame.draw.circle(surf, color, (cx, cy), radius, max(4, radius // 9))
    pygame.draw.circle(surf, (255, 255, 255),
                       (cx - radius // 3, cy - radius // 3), radius // 5)
    pygame.draw.line(surf, color, (cx + radius * 0.7, cy + radius * 0.7),
                     (cx + radius * 1.4, cy + radius * 1.4),
                     max(6, radius // 5))
