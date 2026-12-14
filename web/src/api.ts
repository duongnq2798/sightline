// Typed client for the Sightline API. Shapes mirror sightline/api/app.py and sightline/analysis/*.

export type Side = 'attacker' | 'defender'
export type Confidence = 'high' | 'medium' | 'low' | 'insufficient'

/** games_k / games_n: distinct games behind the k rounds and the n rounds, where the API counts them. */
/** ``deff`` and ``n_eff`` are present when the interval allows for rounds of one game being alike (stats.game_rate). */
export interface Rate { k: number; n: number; p: number; lo: number; hi: number; confidence: Confidence; games_k?: number; games_n?: number; deff?: number; n_eff?: number }

export interface RoundRef {
  game_id: string; round_no: number; date: string | null; opponent: string | null
  event: string | null; won: boolean | null; side: Side | null
}

export interface Team {
  team_id: string; name: string; series_count: number; events: string; last_played: string | null
  games: number; is_cloud9: boolean; circuit: string
}

export interface Meta {
  build: { built_at: string; series: number; source: 'starter' | 'own' }
  /** ANALYSIS_VERSION of the running analysis code; pins record it to know when their copy is stale. */
  analysis_version: number
  /** The team being self-scouted (Cloud9 by default; set with SIGHTLINE_HOME_TEAMS). */
  home: { label: string }
  maps: { map: string; games: number }[]
  teams: Team[]
  cloud9: { team_id: string; name: string }[]
  cloud9_opponents: { team_id: string; vs: string; games: number; last: string }[]
  /** First and last valid game. */
  date_range: { first: string; last: string }
  /** What the views analyse: valid games only. */
  analysed: Record<'series' | 'games' | 'rounds' | 'casts' | 'kills', number>
  /** Everything the build wrote, rolled-back games included (build.series is the series processed). */
  built_totals: Record<'games' | 'rounds' | 'casts' | 'kills', number>
  utility_classes: Record<string, string>
}

export interface TeamOverview {
  team: Team & { other_names: string }
  maps: { map: string; games: number; wins: number; last: string }[]
  players: { player_id: string; name: string; games: number; agents: { agent: string; games: number }[] }[]
  recent: { game_id: string; date: string; map: string; event: string; opponent: string; won: boolean }[]
  games: number
}

/** id (S1, S2…) is the stable key; label is the letter of the nearest published "Site" callout within 25 m, else the id. */
export interface Site { id: string; x: number; y: number; plants: number; radius: number; letter: string | null; label: string }
export interface MapGeom {
  map: string; width: number; height: number; cell_cm: number
  /** Minimap orientation: screen-right = +world y, screen-down = -world x. origin = world x/y of the top-left corner. */
  orientation: 'minimap'; origin: { x: number; y: number }
  points: number; cells_b64: string
  spawns: Partial<Record<Side, { x: number; y: number; n: number }>>
  sites: Site[]
}

export interface SetupPoint { x: number; y: number; t: number | null; vx: number | null; vy: number | null; game_id: string; round_no: number }
/** A league rate counted within ``radius`` (cm) of a setup's centre. */
export type AreaRate = Rate & { radius: number }
export type SetupLabel = 'team_specific' | 'spot_only' | 'map_standard' | 'between'

export interface Setup {
  id: string; ability: string; ability_name: string; class: string; position_is_device: boolean
  agent: string | null; side: Side; x: number; y: number; radius: number; casts: number
  rate_side: Rate; rate_agent: Rate | null; games_with: number; games_total: number
  /** What the rate's n counts, as the setup card prints it: "rounds on Vyse" (per agent-round) or "rounds". */
  rate_label_short: string
  timing: { median: number | null; p25: number | null; p75: number | null; buy_phase_share: number | null }
  aim: { x: number; y: number; consistency: number }
  players: { name: string; casts: number }[]
  near_site: string | null; site_distance_cm: number | null
  /** Place words: nearest callout within 10 m ("at A Lobby", "on B site"), else "N m from B site". */
  place: string
  /** place plus the nearest site's distance when a site is within 25 m of a non-site callout: "at A Sewer (14 m from B site)". */
  place_detail: string
  outcome: { diff: number | null; lo: number | null; hi: number | null; n_with: number; n_without: number; reportable: boolean; win_with?: number; win_without?: number }
  points: SetupPoint[]; evidence: RoundRef[]; evidence_total: number
  baseline?: Rate; lift?: number | null
  /** The league baseline in the area circle, at least 8 m around the same centre (SELF_REVIEW issue 43), and its lift. */
  area_baseline?: AreaRate; area_lift?: number | null
}
export interface SetupsResult { games: number; sides: Partial<Record<Side, { rounds: number; setups: Setup[] }>> }

export interface OpCluster {
  x: number; y: number; radius: number; samples: number
  /** Operator rounds with a position inside the circle in this window, over all of the side's Operator rounds. */
  rate: Rate; forwardness: number | null
  near_site: string | null; site_distance_cm: number | null; place: string; place_detail: string; players: { name: string; samples: number }[]; evidence: RoundRef[]; evidence_total: number
  /** Early (0–20 s) clusters only: Operator rounds with an engagement inside the circle before and after the split. */
  presence?: { split: number; op_rounds: number; before: Rate; after: Rate; before_evidence: RoundRef[]; after_evidence: RoundRef[]; before_evidence_total: number; after_evidence_total: number }
}
export interface OpSide {
  rounds: number; op_rounds: number; op_rate: Rate
  by_economy: Record<'pistol' | 'eco' | 'half' | 'full', Rate>
  /** ``rate``: the holder's Operator rounds over the side's Operator rounds, with its game-allowing interval. */
  holders: { player_id: string; name: string; rounds: number; share: number; rate?: Rate; agents: Record<string, number> }[]
  possession_shifts: (RoundRef & { player: string; t: number })[]; possession_shifts_total: number
  op_rate_evidence: RoundRef[]; op_rate_evidence_total: number
  /** rounds: Operator rounds with a recorded position in the window; op_rounds: the denominator of every spot rate (all Operator rounds on the side). */
  time_buckets: { label: string; from: number; to: number; samples: number; rounds: number; op_rounds: number; clusters: OpCluster[] }[]
  /** Team median forwardness ranked against other teams' medians; percentile is null below the league minimums. */
  aggression: {
    median: number; samples: number; league_teams: number; league_median: number | null
    percentile: number | null; forward_of_team: number | null; min_team_samples: number; min_league_teams: number
  } | null
  engagement_histogram: { t: number; samples: number }[]
  kills: number; opening_kills: number; opening_kill_rate: Rate | null
  opening_kill_points: (RoundRef & { x: number; y: number; vx: number; vy: number; t: number })[]
  deaths_with_op: (RoundRef & { x: number; y: number; t: number; opening: boolean })[]
  points: { x: number; y: number; t: number; player: string; src: string }[]
  round_win: { with_op: Rate | null; without_op: Rate | null }
}
export interface OperatorResult { games: number; sides: Partial<Record<Side, OpSide>> }

export type Economy = 'pistol' | 'eco' | 'half' | 'full'
export interface AttackEconomy {
  rounds: number; planted: number; no_plant: number; sites: Record<string, Rate>
  /** 1 / number of sites; null when the map has no site clusters. */
  chance: number | null
  /** Other teams' share of plants per site in this economy; null when under 20 league plants. */
  league: Record<string, Rate | null>
  /** Sites whose lower bound, Bonferroni-corrected for the ``tests`` economy-site cells, is above both chance and the league share. */
  leans: string[]
  tests?: number
  /** Each site's corrected lower bound, the one the lean test uses. */
  lean_bound?: Record<string, number>
  predictability: number | null
  plant_timing: Record<string, { median: number; p25: number; p75: number; n: number }>
  site_win: Record<string, Rate>
  evidence: Record<string, RoundRef[]>
  evidence_total: Record<string, number>
}
export interface AttackResult { rounds: number; sites: Site[]; by_economy: Partial<Record<Economy, AttackEconomy>> }

export type Layer =
  | { type: 'setup'; setup: Pick<Setup, 'id' | 'x' | 'y' | 'radius' | 'aim' | 'ability' | 'ability_name' | 'class' | 'points' | 'side' | 'position_is_device'> }
  | { type: 'operator'; side: Side }
  /** Operator forwardness (issue 52): positions are shares of the axis from the side's own spawn (0) to the enemy spawn (1). */
  | { type: 'operator_axis'; side: Side; median: number; lo: number; hi: number; league_median: number; rounds: number; league_teams: number }
  | { type: 'operator_cluster'; side: Side; bucket: number; cluster: OpCluster }
  | { type: 'plants'; site: string }
  | { type: 'duel'; duel: { id: string; x: number; y: number; radius: number; side: Side; points: { x: number; y: number; won: boolean; t: number | null }[] } }

export type SelfScoutKind = 'tell_alternative' | 'tell' | 'map_standard'

export interface Finding {
  id: string; kind: 'utility_setup' | 'operator_usage' | 'operator_position' | 'operator_forwardness' | 'attack_site' | 'opening_duel'; class: string; side: Side
  title: string; statement: string; context: string | null; counter: string | null; self_scout_note: string | null
  rate: Rate; baseline?: Rate | null; lift?: number | null; score: number; layer: Layer
  /** Setup findings: the area-circle baseline and lift, and the label both lifts decide (null without a usable baseline). */
  area_baseline?: AreaRate | null; area_lift?: number | null; label?: SetupLabel | null
  /** What the rate's k and n count, e.g. "defense Operator rounds further forward than the league median". */
  rate_label: string
  /** What the self-scout note says (issue 48): a tell naming other teams' counted spot, a tell with none, or a habit
   *  other teams share. Null without a note; missing on pins stored before analysis version 40. */
  self_scout_kind?: SelfScoutKind | null
  /** The same, short, for the compact card (issue 46): neither the side nor the setup, place or site, e.g. "rounds on
   *  Vyse". Optional only because pins stored before analysis version 39 lack it. */
  rate_label_short?: string
  /** Distinct games behind the rate's k rounds and n rounds. */
  games?: { k: number; n: number } | null
  evidence: RoundRef[]; evidence_total: number; player: string | null; agent?: string | null
  /** Setup findings: every game behind the rate's n, newest first, with that game's k and n. */
  per_game?: PerGame[]
  /** Opening-duel findings: of the k duels at the spot, how many the team won. */
  won?: Rate
  /** Operator usage (issue 50): team minus league share, Newcombe 95% interval (team side game-allowing), and the
   *  direction that interval supports: more or less only when it excludes zero. */
  league_difference?: { diff: number; lo: number; hi: number; direction: 'more' | 'less' | 'same' } | null
  /** Opening-duel findings: team share minus league share, Newcombe interval Bonferroni-corrected over `tests` areas. */
  difference?: { diff: number; lo: number; hi: number; tests: number }
}

/** The board's short per-map summary (issue 50): up to three findings that most clearly differ from the league, each
 *  with its rate and the league share and counts (text built in the analysis), or one line saying none does. */
export interface LeagueSummary { lines: { id: string; title: string; text: string }[]; empty: string | null; rule: string }
export type FindingsResult = { findings: Finding[]; summary?: LeagueSummary }

export interface PerGame { game_id: string; date: string | null; opponent: string | null; k: number; n: number }

export interface RoundReplay {
  game: { game_id: string; map: string; date: string; event: string; team1_name: string; team2_name: string }
  round: { round_no: number; att_team: string; def_team: string; att_name: string; def_name: string; winner: string; winner_name: string; win_type: string; plant_x: number | null; plant_y: number | null; plant_t: number | null }
  players: { player_id: string; name: string; team_id: string; side: Side; agent: string; weapon: string | null; death_t: number | null }[]
  casts: { player_id: string; player: string; side: Side; agent: string; ability: string; ability_name: string; class: string; t: number; x: number; y: number; view_x: number | null; view_y: number | null; precise: number }[]
  kills: { t: number; killer: string; victim: string; killer_team: string; weapon: string | null; killer_x: number | null; killer_y: number | null; victim_x: number | null; victim_y: number | null; opening: number }[]
  samples: { player_id: string; side: Side; t: number; x: number; y: number; src: string }[]
}

/** Recency scope: the team's most recent N games on the map, or null for all games. */
export type LastN = 10 | 20 | null
export interface ScopeInfo { games: number; games_all: number; first: string | null; last: string | null; last_n: number | null }

async function get<T>(path: string): Promise<T> {
  const r = await fetch(path)
  if (!r.ok) {
    let detail = ''
    try { detail = (await r.json()).detail } catch { /* not JSON */ }
    throw new ApiError(r.status, detail || r.statusText)
  }
  return r.json() as Promise<T>
}

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) { super(message); this.status = status }
}

const q = (o: Record<string, string | number | boolean | undefined | null>) =>
  Object.entries(o).filter(([, v]) => v !== undefined && v !== null && v !== '').map(([k, v]) => `${k}=${encodeURIComponent(String(v))}`).join('&')

export const api = {
  meta: () => get<Meta>('/api/meta'),
  team: (id: string) => get<TeamOverview>(`/api/teams/${id}`),
  map: (m: string) => get<MapGeom>(`/api/map/${encodeURIComponent(m)}`),
  findings: (team: string, map: string, selfScout: boolean, lastN: LastN) => get<FindingsResult>(`/api/findings?${q({ team, map, self_scout: selfScout, last_n: lastN })}`),
  setups: (team: string, map: string, classes: string[], side: Side | undefined, lastN: LastN) => get<SetupsResult>(`/api/setups?${q({ team, map, classes: classes.join(','), side, last_n: lastN })}`),
  operator: (team: string, map: string, lastN: LastN) => get<OperatorResult>(`/api/operator?${q({ team, map, last_n: lastN })}`),
  attack: (team: string, map: string, lastN: LastN) => get<AttackResult>(`/api/attack?${q({ team, map, last_n: lastN })}`),
  scope: (team: string, map: string, lastN: LastN) => get<ScopeInfo>(`/api/scope?${q({ team, map, last_n: lastN })}`),
  round: (game: string, no: number) => get<RoundReplay>(`/api/round/${game}/${no}`),
}
