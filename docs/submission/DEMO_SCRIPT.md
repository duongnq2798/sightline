# Demo video script (under 3:00)

Rules this follows (from `docs/competition/SUBMISSION_REQUIREMENTS.md`):
- under 3 minutes;
- public on YouTube;
- shows the product working;
- English;
- no third-party music.

Record the real app against the real store at 1440×900, with the browser zoom at 100%. Every number below was read from the store on 2026-12-12 (`ANALYSIS_VERSION` 18). If the store is rebuilt, re-read them before recording.

**Narration:** about 375 words; no shot needs more than about 150 words a minute. The table ends at 2:55, leaving 5 seconds of buffer.
**Sound:** voice only, or a royalty-free track at low volume. No game audio, no Riot or Cloud9 music.

## Before recording

1. Run `python -m sightline warm`, so no view shows a loading state on camera.
2. In the app, clear pins (Match sheet → Clear sheet) and set the recency switch to **All**.
3. Open the app on NRG. It opens on the team Cloud9 met most: NRG, 8 games in the data.

## Script

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:14 | The Tendencies board for NRG on Lotus. Slow push-in on a sightline drawn on the map. | Before a match, a coach watches hours of VOD to find what the other team repeats. Sightline does that counting for you, from official GRID match data, and shows every round it counted. |
| 0:14–0:30 | Hover the top line: "Built from 856 official GRID series · 42,556 rounds". Then click "What it can't see →", hold for 2 s, and close it. | It is built from 856 GRID series and 42,556 rounds. There is no language model in the analysis: every sentence is a template filled with counted rounds, every rate carries a 95% interval, and the limits are one click away. |
| 0:30–0:38 | Click the map chip **Haven**. The board re-ranks. | Here is NRG, the team Cloud9 met most often in this data, on Haven. |
| 0:38–1:05 | Select the top finding, "Toxic Screen lineup at A Sewer". The map draws the cast spot and its aim ray. Zoom on the evidence panel: 30/41, seen in 3 of 4 games, league 5% (66/1458), Team-specific. Then highlight the context line: won 63% (19/30) with it, 82% (9/11) without, 95% CI −41 to +15. | s0m's Viper puts up Toxic Screen from the same spot at A Sewer, 14 metres from B site, in 30 of 41 defense rounds across 3 games. Other teams' Vipers: about 5%. That gap ranks it first, a team habit, not a map standard. NRG won fewer of those rounds, 63 percent against 82, but the interval is wide: a correlation, not proof. |
| 1:05–1:22 | Scroll the evidence list and click one round. The replay opens; scrub to the buy phase and stop on the cast. | Every finding lists its rounds. Open one, and the round replays from the recorded events: here is the wall going up during the buy phase. |
| 1:22–1:35 | Close the replay. Highlight the "Suggested counter" box, then click the pin icon. | Each finding comes with a counter written as a starting point for the coach, and the pin sends it to the match sheet. |
| 1:35–1:50 | Operator tab, still NRG on Haven, Defense. Point at "Rounds with an Operator 24/76", "Who holds it: mada 92%" and the "How far forward" bar. | The Operator view: NRG held an Operator in 24 of 76 defense rounds, mada in 22. Their median spot is ahead of 65% of 106 teams, too close to call as a finding. |
| 1:50–2:02 | Attack tab: the site table with the Chance and League columns. | The Attack view calls a site lean only when it beats both chance and the league in the same economy, and says so when there is none. |
| 2:02–2:22 | Open the team picker and choose **Cloud9** from the "Cloud9 (self-scout)" group, then **Lotus**. Select "Shear at attacker spawn": 50/79, league 4% (148/3601). Highlight the Self-scout note. | Pick Cloud9 itself for a self-scout. On Lotus attack, Xeppaa's Shear watches the flank by the attacker spawn in 50 of 79 rounds; other teams, about 4%. An opponent would see that. The note looks for a flank spot other teams use instead, and says none clears the bar. |
| 2:22–2:32 | Recency switch → **Last 10**. The top line updates the game count and dates. | Teams change, so every view can be cut to the last 10 or 20 games, and the top line says which games are in scope. |
| 2:32–2:40 | Match sheet tab, then the browser's print preview. | The match sheet turns the pinned findings into one printable page, with the evidence line on each call. |
| 2:40–2:50 | PyCharm with the Air tab open on the agent's summary. Then `docs/judging/SELF_REVIEW.md`. | Built in PyCharm: the Claude Agent in JetBrains Air fixed thirteen self-review issues, one commit each, each re-checked against the real data. |
| 2:50–2:55 | The Sightline mark on the graphite background. | Sightline: what they repeat, with the rounds to prove it. |

## Shot notes

- Keep the cursor still while narration reads a number, so judges can read it too.
- Site letters and place names come from a published callout table (valorant-api.com, unofficial); the GRID feed itself does not name them. Read the titles as shown.
- If the NRG Haven finding moves after a rebuild, use whichever finding ranks first and update the numbers in this table first.
- Credits card (optional, 2 s): "Data: official GRID VALORANT data, Cloud9 × JetBrains Sky's The Limit Hackathon 2026. Floor plans are drawn from position data, not Riot artwork."
