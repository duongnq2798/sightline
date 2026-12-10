# Category Selection

Scores run from 1 to 10 and reflect a solo builder with about 33 days left (2026-12-10 → 2027-01-12).

| Criterion | Cat 1 VALORANT scouting | Cat 2 LoL draft/macro | Cat 3 Booth mini game |
|---|---|---|---|
| Fit with the 5 judging criteria | 9 | 8 | 7 |
| Feasibility (solo) | 7 | 8 | 9 |
| Real data available | **10**: GRID feed + ability spatial supplement (3D cast position and aim) | 9: GRID feed with draft actions | 5: data optional |
| Technical depth possible | **9**: spatial clustering, map reconstruction, temporal profiling | 7: draft statistics, Fearless simulation | 5 |
| Innovation room | 9 | 6: draft tools are a crowded genre | 6 |
| Demonstrable functionality | 9 | 9 | 9 |
| Visual "wow" potential | **10**: maps, heatmaps, aim vectors | 6 | 8 |
| Differentiation vs. other entrants | 8: many entrants will plot raw dots; few will cluster *setups* with evidence | 6 | 6 |
| Alignment with the user's mission (intelligence, not dashboards) | 10 | 8 | 3 |
| **Total** | **81** | 67 | 58 |

## Decision: **Category 1 (VAL/GC)**

- Category 1 is the only category with a **dedicated spatial supplement**, which Cloud9 added specifically for it.
  It records exact caster position and aim for each ability cast. This makes the utility-placement blueprint feasible with real data instead of inference.
- The judges' example insights are **spatial and temporal frequencies with evidence**: "60% at (X, Y)" and
  "80% between 0 and 20 s". This matches the planned analytical engine: clustering plus rates with confidence intervals.
- Both Cloud9 rosters (VCT Americas `Cloud9`, Game Changers `Cloud9 GC`) are in the data, so **self-scouting**
  (a "next level" item) works with real data.
- Main risk: complexity and time. Mitigation: build the smallest end-to-end slice first (one map, one team,
  utility setups with evidence), then widen.
