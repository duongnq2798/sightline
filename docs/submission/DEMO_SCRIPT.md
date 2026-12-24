# Demo video script (under 3:00)

Rules this follows (from `docs/competition/SUBMISSION_REQUIREMENTS.md`):
- under 3 minutes: the video runs 2:55;
- public on YouTube;
- shows the product working: every app shot is a capture of the real app on the real store;
- English;
- no third-party music.

**How the video is made.** The source is in [`video/`](../../video/), and every step can be re-run:
- `video/scripts/capture.mjs` drives the real app (Edge, 1440×900 at 2× pixel density) and saves each shot with the positions of the elements the video points at. The captures show numbers derived from GRID data, so they are git-ignored.
- `video/scripts/tts.py` voices `video/narration.json` with ElevenLabs (voice Eric, model `eleven_v3`); each clip was transcribed back with ElevenLabs speech-to-text to check the words.
- The music is an instrumental generated with Eleven Music for this video (`video/scripts/music.py`). There is no game audio and no Riot or Cloud9 music.
- `video/scripts/edit_audio.py` then makes two edits: it ends the JetBrains line at "fifty-five commits", and repeats six bars of the music so its ending lands on the closing card.
- `video/scripts/timeline.mjs` times each scene to its voice clip; Remotion composes and renders it (`npm run render` in `video/`).

Every number below was read from the running app on 2026-12-14 (`ANALYSIS_VERSION` 43) and checked again on 2026-12-25 (version 44), when the app was captured again: none had changed. If the store is rebuilt, re-read them, re-run the capture and the voice, and render again.

**Narration:** 384 words over 2:55. The use cases are illustrations of how a team could use Sightline in its week, not reports of real use.

## Script

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:12 | Typography over a blurred capture of the app: "Monday · 21:00", "Thursday: your team plays NRG", three nights of VOD scrubbing, then "Or ask the data." as the app comes into focus. | It's Monday night. On Thursday, your team plays NRG. You could spend three nights scrubbing VODs, hoping to catch what they repeat. Or you could ask the data. |
| 0:12–0:32 | The Sightline mark draws its sightline; counters run to 817 series and 40,595 rounds, the data the app analyses (the store was built from 856 series; the 98 games the feed rolled back are left out). Then the app on NRG Lotus, the proof line highlighted, and the "What it can't see" panel. | This is Sightline. It analyses official GRID match data, 817 series and 40,595 rounds, and counts what a team does again and again. No AI guesswork: every sentence is filled with counted rounds, and every rate carries its interval. |
| 0:32–1:02 | Chapter: *Use case 1 · Monday 21:00 · Match prep vs NRG*. The cursor clicks **Haven**; the top finding "Toxic Screen lineup at A Sewer" is highlighted, then its statement (30/41, across 3 of 4 games). Bars compare 73% (30/41) with other teams' Vipers at 4.5% (66/1,458) at that spot and 12.1% (176/1,458) within 8 m. The camera moves to the "Differs from the league here" summary, which lists it first. | Pick NRG, then Haven. The board ranks their habits by evidence. At the top: s0m's Viper throws Toxic Screen from the same spot, right by B site, in 30 of 41 defense rounds, across three games. Other teams' Vipers? Five percent at that spot, twelve within eight metres. That gap is why it ranks first, and why it heads the list of what differs from the league. |
| 1:02–1:13 | The evidence list; the cursor opens the first round, Cloud9 vs NRG, Haven R23. The replay plays through the buy phase and zooms in as s0m's Toxic Screen goes up at B. | Don't take my word for it. Every finding lists its rounds, and each round replays from the recorded events. There's the wall, going up in the buy phase. |
| 1:13–1:31 | The context line is highlighted: won 63% (19/30) with the setup, 82% (9/11) without, difference −18 points, 95% CI −44 to +20, "a correlation, not a cause". Then the suggested counter, and the pin. | Sightline also says what it can't promise. NRG actually won fewer of those rounds, 63 percent against 82, but the interval is wide, so that's a correlation, not proof. Then it suggests a counter, and you pin it to your match sheet. |
| 1:31–1:47 | Chapter: *Operator profile · NRG on Ascent*. The cursor clicks **Ascent**; "Operator plays further forward on defense" (further forward than 97% of 78 other teams; 14 of 16 rounds, 3 games), the map's spawn-to-spawn axis with the team median (38%, interval 28%–51%) and the league median (25%), then its counter. | Operator players get the same treatment. On Ascent, NRG's Operator plays further forward than 97 percent of 78 other teams. The counter: bait it early, or flash it before first contact. |
| 1:47–2:10 | Chapter: *Use case 2 · Scrim block · Self-scout Cloud9*. Team picker → **Cloud9**; the board heads "Your tells". "Shear at attacker spawn": 50/79 rounds across 7 games, other teams 4% (148/3,601) at that spot and 19% (673/3,601) within 8 m, then the self-scout note (no counted alternative clears the bar). | Now flip the lens. Pick Cloud9, and Sightline becomes a self-scout. On Lotus attack, Xeppaa sets Shear right by their own spawn in 50 of 79 rounds. Other teams: four percent at that spot, nineteen within eight metres. That's a tell an opponent could read, and Sightline flags it first. |
| 2:10–2:23 | The cursor clicks **Last 10**; the proof line shows "last 10 of 13 games". Chapter: *Use case 3 · Match day*. The match sheet with the pinned findings, a click on **Print**, and the A4 page it prints. | Rosters change, so every view can be cut to the last ten games. On match day, your pinned findings become one printable page for the players, each call with its evidence. |
| 2:23–2:34 | Chapter: *Use case 4 · After the hackathon*. A terminal types `python -m sightline build --feeds ./our-grid-files` and `python -m sightline serve`; badges: runs on your machine, no trackers or cookies, GRID data never leaves it. | And it doesn't stop at this hackathon. Any team can build Sightline from their own GRID files. It runs on your machine, and the data never leaves it. |
| 2:34–2:47 | PyCharm running the tests with coverage, and Air sessions. Cards: 48 issues fixed in JetBrains Air, 55 commits, each reviewed afterwards, 575 tests passing (433 + 142). | I built it in PyCharm. Working inside JetBrains Air, the Claude Agent fixed forty-eight issues from skeptical reviews, in fifty-five commits. |
| 2:47–2:55 | The mark and the line "What they repeat, with the rounds to prove it.", the repository URL, and the event credit. | Sightline. What they repeat, with the rounds to prove it. |

## Shot notes

- The cursor holds still while the narration reads a number, so judges can read it too.
- Site letters and place names come from a published callout table (valorant-api.com, unofficial); the GRID feed itself does not name them. Read the titles as shown.
- If the NRG Haven finding moves after a rebuild, update `video/narration.json` and the scene that shows it before rendering again.
- Credits card (optional, 2 s): "Data: official GRID VALORANT data, Cloud9 × JetBrains Sky's The Limit Hackathon 2026. Floor plans are drawn from position data, not Riot artwork."
