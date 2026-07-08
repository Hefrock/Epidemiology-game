"""Shared game state: the player's detective notebook and progress.

Progress and the earned "Detective Rating" persist to a small JSON file so a
young player can close the game and come back to it.
"""

import json
import os

SAVE_PATH = os.path.join(
    os.path.expanduser("~"), ".epi_detective_save.json")

# Ordered list of the case ids the game ships with.
CASE_ORDER = ["cholera", "mary", "scurvy", "surat", "wastewater"]

CASE_TITLES = {
    "cholera":    "The Broad Street Pump",
    "mary":       "The Healthy Carrier",
    "scurvy":     "The Sailors' Curse",
    "surat":      "The Surat Plague",
    "wastewater": "The Sewage Signal",
}


class GameState:
    def __init__(self):
        self.completed = {}          # case_id -> stars (0..3)
        self.clues = {}              # case_id -> set of clue ids found
        self.current_case = None
        self.load()

    # -- progress --------------------------------------------------------
    def is_unlocked(self, case_id):
        idx = CASE_ORDER.index(case_id)
        if idx == 0:
            return True
        return CASE_ORDER[idx - 1] in self.completed

    def complete_case(self, case_id, stars):
        best = max(self.completed.get(case_id, 0), stars)
        self.completed[case_id] = best
        self.save()

    def total_stars(self):
        return sum(self.completed.values())

    # -- clues -----------------------------------------------------------
    def add_clue(self, case_id, clue_id):
        self.clues.setdefault(case_id, set()).add(clue_id)

    def has_clue(self, case_id, clue_id):
        return clue_id in self.clues.get(case_id, set())

    # -- persistence -----------------------------------------------------
    def save(self):
        try:
            with open(SAVE_PATH, "w") as f:
                json.dump({"completed": self.completed}, f)
        except OSError:
            pass  # saving is a nicety, never fatal

    def load(self):
        try:
            with open(SAVE_PATH) as f:
                data = json.load(f)
            self.completed = {k: int(v)
                              for k, v in data.get("completed", {}).items()}
        except (OSError, ValueError):
            self.completed = {}
