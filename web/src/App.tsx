import { useEffect, useMemo, useRef, useState } from 'react'
import { api, type Finding, type LastN, type Meta, type RoundRef, type Team } from './api'
import { ErrorBox, Skeleton, Wordmark } from './components/bits'
import { MapChips } from './components/MapChips'
import { RoundReplay } from './components/RoundReplay'
import { useAsync, useLocalStorage, useStoredPins } from './hooks'
import { isPinned, mergeRefreshed, scopeKey, staleScopes, togglePin as toggle, unpin, type Analysis, type PinScope } from './pins'
import { Attack } from './views/Attack'
import { MatchSheet } from './views/MatchSheet'
import { Operator } from './views/Operator'
import { Tendencies } from './views/Tendencies'
import { Utility } from './views/Utility'

type Tab = 'tendencies' | 'utility' | 'operator' | 'attack' | 'sheet'
const TABS: [Tab, string][] = [['tendencies', 'Tendencies'], ['utility', 'Utility'], ['operator', 'Operator'], ['attack', 'Attack'], ['sheet', 'Match sheet']]

export default function App() {
  const meta = useAsync(() => api.meta(), [])
  if (meta.error) return <div className="app"><div style={{ padding: 24 }}><ErrorBox error={meta.error} onRetry={meta.reload} /></div></div>
  if (!meta.data) return (
    <div className="app" aria-busy="true">
      <div className="proofline"><span>Loading the analysis store…</span></div>
      <div className="topbar"><span className="wordmark"><Wordmark /><span className="name">Sightline</span></span></div>
      <div style={{ padding: 16 }}><Skeleton h={480} /></div>
    </div>
  )
  return <Shell meta={meta.data} />
}

/** Open on the team the home team (Cloud9 by default) has met most often: the scouting job this product exists for. */
function defaultTeam(m: Meta): string {
  return m.cloud9_opponents[0]?.team_id ?? m.teams.filter((t) => !t.is_cloud9).sort((a, b) => b.games - a.games)[0]?.team_id ?? m.teams[0].team_id
}

function Shell({ meta }: { meta: Meta }) {
  const [teamId, setTeamId] = useLocalStorage<string>('sl.team', defaultTeam(meta))
  const team = meta.teams.find((t) => t.team_id === teamId) ?? meta.teams[0]
  const overview = useAsync(() => api.team(team.team_id), [team.team_id])
  const [mapPref, setMapPref] = useLocalStorage<Record<string, string>>('sl.map', {})
  const teamMaps = overview.data?.maps ?? []
  const map = (mapPref[team.team_id] && teamMaps.some((m) => m.map === mapPref[team.team_id])) ? mapPref[team.team_id] : teamMaps[0]?.map ?? null
  const [tab, setTab] = useLocalStorage<Tab>('sl.tab', 'tendencies')
  const { pins, setPins, dropped } = useStoredPins()
  const [replay, setReplay] = useState<{ r: RoundRef; player?: string | null } | null>(null)
  const [limits, setLimits] = useState(false)
  const [lastN, setLastN] = useLocalStorage<LastN>('sl.lastn', null)
  const selfScout = team.is_cloud9

  const geom = useAsync(() => (map ? api.map(map) : new Promise<never>(() => {})), [map])
  const findings = useAsync(() => (map ? api.findings(team.team_id, map, selfScout, lastN) : new Promise<never>(() => {})), [team.team_id, map, selfScout, lastN])
  const scope = useAsync(() => (map ? api.scope(team.team_id, map, lastN) : new Promise<never>(() => {})), [team.team_id, map, lastN])
  const sc = scope.data

  // Pins are keyed by team, map, self-scout and Games scope with the finding id (finding ids repeat across team-maps).
  const analysis: Analysis = useMemo(() => ({ version: meta.analysis_version ?? null, builtAt: meta.build.built_at ?? null }), [meta])
  const pinScope: PinScope | null = map ? { team: team.team_id, map, selfScout, lastN } : null
  const togglePin = (f: Finding) => {
    if (pinScope) setPins((ps) => toggle(ps, pinScope, team.name, f, analysis, new Date().toISOString()))
  }
  // When the sheet opens, re-fetch each scope with a pin copied under another analysis and replace the copies.
  const [failedScopes, setFailedScopes] = useState<string[]>([])
  const inflight = useRef(new Set<string>())
  useEffect(() => {
    if (tab !== 'sheet') return
    for (const s of staleScopes(pins, analysis)) {
      const k = scopeKey(s)
      if (inflight.current.has(k) || failedScopes.includes(k)) continue
      inflight.current.add(k)
      api.findings(s.team, s.map, s.selfScout, s.lastN)
        .then((r) => setPins((ps) => mergeRefreshed(ps, s, r.findings, analysis)))
        .catch(() => setFailedScopes((f) => (f.includes(k) ? f : [...f, k])))
        .finally(() => inflight.current.delete(k))
    }
  }, [tab, pins, analysis, failedScopes, setPins])
  const a = meta.analysed

  return (
    <div className="app">
      <div className="proofline" role="note">
        <span className="wide">Analyses {a.series.toLocaleString()} official GRID series · {a.games.toLocaleString()} games · {a.rounds.toLocaleString()} rounds · every finding lists its rounds</span>
        <span className="narrow">{a.series.toLocaleString()} GRID series · {a.rounds.toLocaleString()} rounds</span>
        {map && sc && (
          <span className="scope-line" aria-live="polite">
            {team.name} on {map}: {sc.last_n ? `last ${sc.games} of ${sc.games_all} games` : `all ${sc.games} games`}{sc.first ? ` · ${sc.first} to ${sc.last}` : ''}
            <span className="wide"> · league baselines use all games</span>
          </span>
        )}
        <button onClick={() => setLimits(true)}>What it can't see →</button>
      </div>

      <header className="topbar">
        <a className="wordmark" href="/" aria-label="Sightline home">
          <Wordmark />
          <span><span className="name">Sightline</span><span className="tag">Opponent tendencies from official match data</span></span>
        </a>
        <div className="scope">
          <div className="field">
            <span className="scope-label">{selfScout ? 'Self-scout' : 'Scouting'}</span>
            <TeamPicker teams={meta.teams} opponents={meta.cloud9_opponents} home={meta.home.label} value={team} onChange={(id) => setTeamId(id)} />
          </div>
          <div className="field maps">
          <span className="scope-label">Map</span>
          <MapChips>
            {overview.loading && <Skeleton h={32} style={{ width: 260, borderRadius: 999 }} />}
            {teamMaps.map((m) => (
              <button key={m.map} className="chip map" aria-pressed={m.map === map} onClick={() => setMapPref({ ...mapPref, [team.team_id]: m.map })}>
                {m.map} <span className="n">{m.games}</span>
              </button>
            ))}
          </MapChips>
          </div>
        </div>
      </header>

      <div className="tabbar">
      <nav className="tabs" role="tablist" aria-label="Views">
        {TABS.map(([k, l]) => (
          <button key={k} role="tab" className="tab" aria-selected={tab === k} onClick={() => setTab(k)}>
            {l}{k === 'sheet' && pins.length > 0 && <span className="count">{pins.length}</span>}
            {k === 'tendencies' && findings.data && <span className="count">{findings.data.findings.length}</span>}
          </button>
        ))}
      </nav>
        {tab !== 'sheet' && (
          <div className="recency">
            <span className="scope-label" id="recency-l">Games</span>
            <div className="seg" role="group" aria-labelledby="recency-l">
              {([[null, 'All'], [10, 'Last 10'], [20, 'Last 20']] as [LastN, string][]).map(([n, l]) => (
                <button key={l} className="chip" aria-pressed={lastN === n} onClick={() => setLastN(n)}>{l}</button>
              ))}
            </div>
          </div>
        )}
      </div>

      <main>
        {overview.error ? <div style={{ padding: 16 }}><ErrorBox error={overview.error} onRetry={overview.reload} /></div> : !map && !overview.loading ? (
          <div className="empty">This team has no valid games in the data.</div>
        ) : map && (
          <>
            {tab === 'tendencies' && <Tendencies findings={findings} geom={geom} isPinned={(f) => !!pinScope && isPinned(pins, pinScope, f)} togglePin={togglePin}
              onRound={(r, player) => setReplay({ r, player })} selfScout={selfScout} teamName={team.name} mapName={map} />}
            {tab === 'utility' && <Utility team={team.team_id} map={map} lastN={lastN} geom={geom} onRound={(r, player) => setReplay({ r, player })} />}
            {tab === 'operator' && <Operator team={team.team_id} map={map} lastN={lastN} geom={geom} selfScout={selfScout} onRound={(r, player) => setReplay({ r, player })} />}
            {tab === 'attack' && <Attack team={team.team_id} map={map} lastN={lastN} geom={geom} selfScout={selfScout} onRound={(r) => setReplay({ r })} />}
          </>
        )}
        {tab === 'sheet' && <MatchSheet items={pins} unpin={(key) => setPins((ps) => unpin(ps, key))} clear={() => setPins(() => [])} analysis={analysis} source={meta.build.source} dropped={dropped} failedScopes={failedScopes} />}
      </main>

      <footer className="footer">
        Runs on this machine · No trackers, no cookies · GRID data never leaves the local store<span className="foot-extra"> · Patterns describe past games; correlation is labelled as correlation.</span>
      </footer>

      {replay && (
        <RoundReplay gameId={replay.r.game_id} roundNo={replay.r.round_no} geom={geom.data} focusPlayer={replay.player} onClose={() => setReplay(null)} />
      )}
      {limits && <Limits meta={meta} onClose={() => setLimits(false)} />}
    </div>
  )
}

function TeamPicker({ teams, opponents, home, value, onChange }: { teams: Team[]; opponents: Meta['cloud9_opponents']; home: string; value: Team; onChange: (id: string) => void }) {
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const ref = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (!open) return
    input.current?.focus()
    const close = (e: MouseEvent) => { if (!ref.current?.contains(e.target as Node)) setOpen(false) }
    document.addEventListener('mousedown', close)
    return () => document.removeEventListener('mousedown', close)
  }, [open])
  const groups = useMemo(() => {
    const ql = q.trim().toLowerCase()
    const list = teams.filter((t) => !ql || t.name.toLowerCase().includes(ql))
    const c9 = list.filter((t) => t.is_cloud9)
    const oppIds = [...new Set(opponents.map((o) => o.team_id))]
    const opp = oppIds.map((id) => list.find((t) => t.team_id === id)).filter((t): t is Team => !!t && !t.is_cloud9)
    const by: Record<string, Team[]> = {}
    for (const t of list.filter((t) => !t.is_cloud9 && !oppIds.includes(t.team_id))) (by[t.circuit] ??= []).push(t)
    for (const k of Object.keys(by)) by[k].sort((a, b) => b.games - a.games)
    return [[`${home} (self-scout)`, c9] as [string, Team[]], [`${home} opponents`, opp] as [string, Team[]], ...Object.entries(by).sort((a, b) => b[1].length - a[1].length)].filter(([, v]) => v.length)
  }, [teams, q, opponents, home])
  const pick = (id: string) => { onChange(id); setOpen(false); setQ('') }
  return (
    <div className="picker" ref={ref} onKeyDown={(e) => { if (e.key === 'Escape') setOpen(false) }}>
      <button className="picker-btn" aria-haspopup="listbox" aria-expanded={open} onClick={() => setOpen(!open)}>
        {value.is_cloud9 && <span className="c9-dot" aria-hidden="true" />}
        <span className="team-name">{value.name}</span>
        <span className="ledger muted" style={{ fontSize: 11 }}>{value.games} games</span>
        <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.5" /></svg>
      </button>
      {open && (
        <div className="picker-pop">
          <label className="sr-only" htmlFor="team-q">Find a team</label>
          <input id="team-q" ref={input} value={q} onChange={(e) => setQ(e.target.value)} placeholder={`Find a team (${teams.length})`} autoComplete="off" />
          <div role="listbox" aria-label="Teams">
            {groups.map(([g, list]) => (
              <div key={g}>
                <div className="picker-group">{g}</div>
                {list.map((t) => (
                  <button key={t.team_id} role="option" aria-selected={t.team_id === value.team_id} className="picker-item" onClick={() => pick(t.team_id)}>
                    <span>{t.is_cloud9 && <span className="c9-dot" aria-hidden="true" />}{t.name}</span>
                    <span className="ledger muted" style={{ fontSize: 11 }}>{t.games} games · {t.last_played?.slice(0, 10) ?? '–'}</span>
                  </button>
                ))}
              </div>
            ))}
            {groups.length === 0 && <p className="muted" style={{ padding: 8, margin: 0 }}>No team matches “{q}”.</p>}
          </div>
        </div>
      )}
    </div>
  )
}

function Limits({ meta, onClose }: { meta: Meta; onClose: () => void }) {
  const btn = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    btn.current?.focus()
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', k)
    return () => window.removeEventListener('keydown', k)
  }, [onClose])
  const a = meta.analysed
  const rolledBack = meta.built_totals.games - a.games
  return (
    <div className="modal-back" onClick={onClose}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="lim-h" style={{ width: 'min(720px, 100%)' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-head">
          <h2 id="lim-h">What Sightline can and cannot see</h2>
          <button ref={btn} className="icon-btn" onClick={onClose} aria-label="Close">✕</button>
        </div>
        <div style={{ padding: '6px 20px 20px', lineHeight: 1.6 }}>
          <h3 className="proclaim" style={{ fontSize: 16, margin: '14px 0 4px' }}>The source</h3>
          <p style={{ margin: 0 }}>
            {meta.build.source === 'own' ? 'GRID VALORANT series files you supplied' : 'Official GRID VALORANT data released for this hackathon'}. Analysed: {a.series.toLocaleString()} series, {a.games.toLocaleString()} games, {a.rounds.toLocaleString()} rounds,
            {' '}{a.casts.toLocaleString()} ability casts and {a.kills.toLocaleString()} kills, {meta.date_range.first.slice(0, 10)} to {meta.date_range.last.slice(0, 10)}.
            {' '}Built from {meta.build.series.toLocaleString()} series; the {rolledBack.toLocaleString()} games the feed rolled back are in the store but excluded from every view. Nothing is invented or generated by a language model: every statement is a template filled by counted rounds. One thing is estimated: an ability cast's position and aim are interpolated by GRID's supplement between the position frames either side of the cast (up to about 1 s apart in VCT Americas 2025 games, which include every Cloud9 and NRG game); kill, plant and Operator positions come from the events themselves.
          </p>
          <h3 className="proclaim" style={{ fontSize: 16, margin: '14px 0 4px' }}>Where it stops</h3>
          <ul style={{ margin: 0, paddingLeft: 18 }}>
            <li>Positions exist only when something happens (damage, kill, ability, pickup, plant). There is no continuous movement path.</li>
            <li>Ability landing spots are not in the data. Thrown utility, including thrown traps such as Nanoswarm, Razorvine and Barrier Mesh, shows where it was thrown from and the aim direction; placeable devices are set at the caster.</li>
            <li>The GRID data does not name sites or places. Site letters and place names (“at A Lobby”) come from a published callout table (valorant-api.com, unofficial): a plant cluster takes the letter of the nearest site callout within 25 m, and a position is named after a callout within 10 m, otherwise “N m from B site”.</li>
            <li>VCT Americas 2025 games carry a lower position sample rate, so their positions are sparser.</li>
            <li>Every habit’s rate shows its 95% Wilson interval; league rates show their counts. Patterns from fewer than 6 rounds are marked “too few rounds” and never ranked, and neither are habits seen in fewer than 3 games: rounds of one game share a line-up and a plan, so they are not independent. For the same reason a team’s rates are given a wider interval when they swing from game to game: Wilson at an effective number of rounds, the rounds divided by how much more the rate varies over games than independent rounds would.</li>
            <li>Win-rate differences are associations. Buying an Operator or running a setup also tracks economy and opponent.</li>
            <li>Tendencies describe past games. Teams change; the date range and game count sit next to every finding.</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
