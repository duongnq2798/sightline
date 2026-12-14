"""Ability taxonomy: GRID ability ID -> (agent, display name, utility class).

Utility classes follow the priority order in the Category 1 brief:
placeable (and thrown sentinel devices) > recon > smoke > stall > flash, followed by damage, mobility, support
and ultimate.

What a cast position means depends on the class:

* ``placeable``: the device is set down at or near the caster, so the cast position is a good proxy for
  the device's location. These are labelled "setup". Shear and Arc Rose belong here: they are set at a
  short-range aim point next to the caster, like Spycam, not thrown.
* ``thrown``: sentinel devices that are thrown and deploy where they land (Nanoswarm, Razorvine, Barrier
  Mesh). They are traps like the placeables, but the cast position is the throw spot, as for any thrown
  utility below.
* thrown or projected utility (recon, smoke, stall, flash, damage): the cast position is the **throw spot**
  (often a lineup) and ``view`` is the aim direction. The landing point is **not** in the data and is
  never shown as if it were known.
"""
from __future__ import annotations

UTILITY_CLASSES = {
    "placeable": "Placeable sentinel utility (traps, alarms, cameras, deployables)",
    "thrown": "Thrown sentinel devices (Nanoswarm, Razorvine, Barrier Mesh): throw spot plus aim",
    "recon": "Recon / information",
    "smoke": "Smokes and vision blockers",
    "stall": "Area denial, slows, walls and concussions",
    "flash": "Flashes and blinds",
    "damage": "Damage utility",
    "mobility": "Movement",
    "support": "Heals, revives and team buffs",
    "ultimate": "Ultimates",
    "other": "Unclassified",
}

# Placed on the ground or wall next to the caster: cast position ~ device position.
PLACEABLE_IS_LOCAL = {"placeable"}
# Sentinel devices, placed or thrown: the classes setup detection clusters by default.
DEVICE_CLASSES = ("placeable", "thrown")

_A = {
    # Sentinels
    "cypher": {"trapwire": ("Trapwire", "placeable"), "cyber-cage": ("Cyber Cage", "smoke"),
               "spycam": ("Spycam", "placeable"), "neural-theft": ("Neural Theft", "ultimate")},
    "killjoy": {"alarmbot": ("Alarmbot", "placeable"), "nanoswarm": ("Nanoswarm", "thrown"),
                "turret": ("Turret", "placeable"), "lockdown": ("Lockdown", "ultimate")},
    "chamber": {"trademark": ("Trademark", "placeable"), "headhunter": ("Headhunter", "other"),
                "rendezvous": ("Rendezvous", "mobility"), "tour-de-force": ("Tour De Force", "ultimate")},
    "vyse": {"razorvine": ("Razorvine", "thrown"), "shear": ("Shear", "placeable"),
             "arc-rose": ("Arc Rose", "placeable"), "steel-garden": ("Steel Garden", "ultimate")},
    "deadlock": {"gravnet": ("GravNet", "stall"), "sonic-sensor": ("Sonic Sensor", "placeable"),
                 "barrier-mesh": ("Barrier Mesh", "thrown"), "annihilation": ("Annihilation", "ultimate")},
    "sage": {"barrier-orb": ("Barrier Orb", "stall"), "slow-orb": ("Slow Orb", "stall"),
             "healing-orb": ("Healing Orb", "support"), "resurrection": ("Resurrection", "ultimate")},
    # Controllers
    "omen": {"shrouded-step": ("Shrouded Step", "mobility"), "paranoia": ("Paranoia", "flash"),
             "dark-cover": ("Dark Cover", "smoke"), "from-the-shadows": ("From the Shadows", "ultimate")},
    "brimstone": {"stim-beacon": ("Stim Beacon", "support"), "incendiary": ("Incendiary", "stall"),
                  "sky-smoke": ("Sky Smoke", "smoke"), "orbital-strike": ("Orbital Strike", "ultimate")},
    "viper": {"snake-bite": ("Snake Bite", "stall"), "poison-cloud": ("Poison Cloud", "smoke"),
              "toxic-screen": ("Toxic Screen", "smoke"), "viper's-pit": ("Viper's Pit", "ultimate")},
    "astra": {"gravity-well": ("Gravity Well", "stall"), "nova-pulse": ("Nova Pulse", "stall"),
              "nebula-dissipate": ("Nebula / Dissipate", "smoke"), "stars": ("Astral Form (stars)", "smoke"),
              "astral-form": ("Astral Form", "smoke"), "cosmic-divide": ("Cosmic Divide", "ultimate")},
    "harbor": {"cascade": ("Cascade", "smoke"), "cove": ("Cove", "smoke"), "high-tide": ("High Tide", "smoke"),
               "reckoning": ("Reckoning", "ultimate")},
    "clove": {"ruse": ("Ruse", "smoke"), "meddle": ("Meddle", "stall"), "pick-me-up": ("Pick-Me-Up", "support"),
              "not-dead-yet": ("Not Dead Yet", "ultimate")},
    # Initiators
    "sova": {"owl-drone": ("Owl Drone", "recon"), "shock-bolt": ("Shock Bolt", "damage"),
             "recon-bolt": ("Recon Bolt", "recon"), "hunters-fury": ("Hunter's Fury", "ultimate"),
             "hunter's-fury": ("Hunter's Fury", "ultimate")},
    "fade": {"seize": ("Seize", "stall"), "haunt": ("Haunt", "recon"), "prowler": ("Prowler", "recon"),
             "nightfall": ("Nightfall", "ultimate")},
    "skye": {"regrowth": ("Regrowth", "support"), "trailblazer": ("Trailblazer", "recon"),
             "guiding-light": ("Guiding Light", "flash"), "seekers": ("Seekers", "ultimate")},
    "breach": {"aftershock": ("Aftershock", "damage"), "flashpoint": ("Flashpoint", "flash"),
               "fault-line": ("Fault Line", "stall"), "rolling-thunder": ("Rolling Thunder", "ultimate")},
    "kay/o": {"frag/ment": ("FRAG/ment", "damage"), "fragment": ("FRAG/ment", "damage"), "frag-ment": ("FRAG/ment", "damage"),
              "flash/drive": ("FLASH/drive", "flash"), "flash-drive": ("FLASH/drive", "flash"),
              "zero/point": ("ZERO/point", "recon"), "zero-point": ("ZERO/point", "recon"),
              "null/cmd": ("NULL/cmd", "ultimate"), "null-cmd": ("NULL/cmd", "ultimate")},
    "gekko": {"mosh-pit": ("Mosh Pit", "stall"), "wingman": ("Wingman", "recon"), "dizzy": ("Dizzy", "flash"),
              "thrash": ("Thrash", "ultimate")},
    "tejo": {"stealth-drone": ("Stealth Drone", "recon"), "special-delivery": ("Special Delivery", "stall"),
             "guided-salvo": ("Guided Salvo", "damage"), "armageddon": ("Armageddon", "ultimate")},
    # Duelists
    "jett": {"cloudburst": ("Cloudburst", "smoke"), "updraft": ("Updraft", "mobility"),
             "tailwind": ("Tailwind", "mobility"), "blade-storm": ("Blade Storm", "ultimate")},
    "raze": {"boom-bot": ("Boom Bot", "damage"), "blast-pack": ("Blast Pack", "mobility"),
             "paint-shells": ("Paint Shells", "damage"), "showstopper": ("Showstopper", "ultimate")},
    "phoenix": {"blaze": ("Blaze", "stall"), "curveball": ("Curveball", "flash"), "hot-hands": ("Hot Hands", "stall"),
                "run-it-back": ("Run it Back", "ultimate")},
    "reyna": {"leer": ("Leer", "flash"), "devour": ("Devour", "support"), "dismiss": ("Dismiss", "mobility"),
              "empress": ("Empress", "ultimate")},
    "yoru": {"fakeout": ("Fakeout", "other"), "blindside": ("Blindside", "flash"), "gatecrash": ("Gatecrash", "mobility"),
             "dimensional-drift": ("Dimensional Drift", "ultimate")},
    "neon": {"fast-lane": ("Fast Lane", "smoke"), "relay-bolt": ("Relay Bolt", "stall"), "high-gear": ("High Gear", "mobility"),
             "overdrive": ("Overdrive", "ultimate")},
    "iso": {"contingency": ("Contingency", "stall"), "undercut": ("Undercut", "stall"), "double-tap": ("Double Tap", "other"),
            "kill-contract": ("Kill Contract", "ultimate")},
    "waylay": {"saturate": ("Saturate", "stall"), "lightspeed": ("Lightspeed", "mobility"), "light-speed": ("Lightspeed", "mobility"),
               "refract": ("Refract", "mobility"), "convergent-paths": ("Convergent Paths", "ultimate")},
}

# Placeables whose official description (the agent pages on playvalorant.com, read 2026-12-14) says they reveal,
# scan for or detect enemies. Only these get the flank-watch wording and the "will be detected" counter (issue 53).
# Shear (a wall trap), Arc Rose (a flash: "REUSE to blind all players looking at it") and Alarmbot ("hunts down
# enemies that get in range", no reveal or alert) do not say so; Spycam's and Turret's descriptions were not on the
# pages, so they are not confirmed and get the neutral wording too.
DETECTS_ENEMIES: dict[str, str] = {
    "trapwire": "Enemy players who cross a tripwire will be tethered, revealed, and dazed",
    "trademark": "EQUIP a trap that scans for enemies.",
    "sonic-sensor": "The sensor monitors an area for enemies making sound.",
}

ABILITIES: dict[str, tuple[str, str, str]] = {}
for _agent, _abs in _A.items():
    for _aid, (_name, _cls) in _abs.items():
        ABILITIES.setdefault(_aid, (_agent, _name, _cls))


def classify(ability_id: str | None, slot: str | None = None) -> str:
    if ability_id in ABILITIES:
        return ABILITIES[ability_id][2]
    if slot == "ULTIMATE":
        return "ultimate"
    return "other"


def display_name(ability_id: str | None) -> str:
    if ability_id in ABILITIES:
        return ABILITIES[ability_id][1]
    return (ability_id or "unknown").replace("-", " ").title()


def detects_enemies(ability_id: str | None) -> bool:
    """Whether the ability's official description says it reveals, scans for or detects enemies."""
    return ability_id in DETECTS_ENEMIES


def is_local_placement(ability_id: str | None) -> bool:
    return classify(ability_id) in PLACEABLE_IS_LOCAL
