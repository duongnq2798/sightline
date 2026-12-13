# Competition Verification

Verified directly in the browser on **2026-12-10** from the official pages:

- Overview: https://cloud9.devpost.com/
- Official Rules: https://cloud9.devpost.com/rules
- Submission Specifics: https://cloud9.devpost.com/details/submission-specifics
- Resources: https://cloud9.devpost.com/resources
- Official data: https://github.com/cloud9esports/stl-hackathon-2026-grid-starter

## Edition

| Item | Verified value |
|---|---|
| Title | Cloud9 x JetBrains: Sky's The Limit Hackathon **2026** |
| Sponsor / Administrator | Cloud9 Esports, Inc. / Devpost, Inc. |
| Registration & submission | 2026-11-17 11:00 PT → **2027-01-12 11:00 PT** (= 2027-01-13 02:00 GMT+7) |
| Judging | 2027-01-27 → 2027-02-03 |
| Winners | on or around 2027-02-08 |
| Status on 2026-12-10 | Open, 34 days left, ~2,778 participants |

### The earlier discrepancy is resolved

The brief warned that the homepage and the Rules page showed different editions. On 2026-12-10 the
homepage, Rules and Submission Specifics all show the **2026 edition** with the same three categories and
the same dates. No 2025-edition content was found on the current pages. The 2025 hackathon is only linked
from Resources as "previous hackathon inspiration".

## Categories (current)

1. **Category 1 (VAL/GC):** VALORANT Tactical Scouting, Utility Placement & Operator Profiler.
2. **Category 2 (LoL):** Macro Scouting & Draft Management System (Fearless Draft organizer blueprint).
3. **Category 3:** Event Mini Game (Rider recommended).

Bonus: **Best AI-Powered Workflow Story**: a case study or short video. A repo write-up such as `AI_SHOWCASE.md` is explicitly allowed.

## Mandatory technology

- At least one JetBrains tool: an IDE (IntelliJ IDEA, PyCharm, WebStorm, Rider, DataGrip), **JetBrains Air**, or **Junie**.
  Any of these is enough. Junie and Air are **optional**. Other editors may be used alongside.
- Committing `.idea`, `.junie` or `.air` folders is *encouraged* as evidence.
- GRID data is **optional** for every category.

## Judging

- Stage 1: pass/fail. Does it fit the theme and reasonably apply the required JetBrains tools?
- Stage 2: five **equally weighted** criteria: Technological Implementation, Design, Potential Impact,
  Quality of the Idea, **Presentation** (new compared with the four criteria in the brief).
- Tie-break: criteria in the listed order, so Technological Implementation comes first.

## Prizes

| Prize | Award |
|---|---|
| Best of each category (x3) | $6,000 + $100 C9 gift card + 1-yr JetBrains All Products Pack + GRID Premium Media Package + GDC 2027 pass + trip (flight + hotel) |
| Runner-up of each category (x3) | $2,000 + $100 gift card + 1-yr All Products Pack |
| Best AI-Powered Workflow Story | $1,000 + $100 gift card + 1-yr All Products Pack |

A project can win at most one category prize and one bonus prize.

**Multiple submissions** (Official Rules, read again 2026-12-14): "An Entrant may submit more than one Submission, however, each Submission must be unique and substantially different from each of the Entrant's other Submissions, as determined by the Sponsor and Devpost in their sole discretion." The prize limit is per project ("A project can only win one (1) category prize and up to one (1) bonus prize"), not per entrant. Category 2 asks for a League of Legends coaching platform (a Macro Scouting Tool or a Modular Draft Organizer for Fearless Draft, or the entrant's own; GRID data optional). Category 3 asks for a mini game playable at a Cloud9 booth or event, built with a JetBrains tool (Rider recommended); any data may be used.

## GRID data access (verified)

No application is needed. Cloud9 publishes official GRID data for the hackathon as a GitHub repository:
857 VALORANT series (2,081 maps), 745 LoL series, a VALORANT **ability-cast spatial supplement** (caster 3D
position, aim and velocity at each cast) and `meta/` lookup tables. Cloud9 appears as `Cloud9` (VCT Americas),
`Cloud9 GC` (Game Changers) and `Cloud9 Kia` (LCS).

License (see `DATA_STRATEGY.md`): proprietary, hackathon use only, **never commit the data or derived extracts**,
no redistribution, no commercial use. AI tools may be used if training opt-out is enabled. The user confirmed
that Claude's "Help improve Claude" setting is off.

## Items still to confirm

- None blocking. One open point: whether a **publicly hosted** demo showing aggregate statistics counts as
  "showing results to judges" (allowed) or "publishing derived data" (not allowed). Until it is clarified in the
  Cloud9 Discord, the default plan is a judge-run local build, which the rules accept ("a repository with install
  instructions"), plus a YouTube demo video.
