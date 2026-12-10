"""Weapon classes used to describe a player's loadout. Game knowledge, not data."""
from __future__ import annotations

# Higher rank = the weapon a player would carry as their primary.
WEAPON_CLASS: dict[str, tuple[str, int]] = {
    "operator": ("sniper", 100),
    "outlaw": ("sniper", 95),
    "marshal": ("sniper", 60),
    "odin": ("heavy", 90),
    "ares": ("heavy", 70),
    "vandal": ("rifle", 92),
    "phantom": ("rifle", 92),
    "guardian": ("rifle", 80),
    "bulldog": ("rifle", 78),
    "judge": ("shotgun", 65),
    "bucky": ("shotgun", 50),
    "spectre": ("smg", 68),
    "stinger": ("smg", 55),
    "sheriff": ("pistol", 40),
    "ghost": ("pistol", 30),
    "bandit": ("pistol", 30),
    "frenzy": ("pistol", 25),
    "shorty": ("pistol", 20),
    "classic": ("pistol", 10),
}

OPERATOR_IDS = {"operator"}


def primary_weapon(item_ids: list[str | None]) -> str | None:
    best, best_rank = None, -1
    for i in item_ids:
        if i in WEAPON_CLASS and WEAPON_CLASS[i][1] > best_rank:
            best, best_rank = i, WEAPON_CLASS[i][1]
    return best
