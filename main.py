#!/usr/bin/env python3
"""Outbreak! — The Epidemiology Detective.

Run with:  python3 main.py

A detective game for tweens and teens that teaches real epidemiology through
three landmark cases: the Broad Street cholera pump, the healthy carrier
Mary Mallon, and James Lind's scurvy trial. Every wrong guess teaches you
something new about how disease detectives actually think.
"""

from epi_detective.engine.game import Game
from epi_detective.menu import TitleScene


def main():
    game = Game()
    game.start(lambda manager: TitleScene(manager))


if __name__ == "__main__":
    main()
