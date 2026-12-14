import { useMemo, useState } from 'react'
import { api, type LastN, type MapGeom, type RoundRef, type Setup, type Side } from '../api'
import { CardTitle, ConfGlyph, Empty, ErrorBox, LeagueRows, Lift, RateBar, SideTag, Skeleton, sideColor } from '../components/bits'
import { MapView, Sightline } from '../components/MapView'
import { clock, clockRange, pct, rateText, roundsShown, title } from '../format'
import { useAsync, type Async } from '../hooks'

const CLASSES = [
  ['placeable', 'Placeable'], ['thrown', 'Thrown traps'], ['recon', 'Recon'], ['smoke', 'Smokes'], ['stall', 'Stall'], ['flash', 'Flashes'],
] as const

export function Utility({ team, map, lastN, geom, onRound }: {
  team: string; map: string; lastN: LastN; geom: Async<MapGeom>; onRound: (r: RoundRef, player?: string | null) => void
}) {
  const [side, setSide] = useState<Side>('defender')
  const [cls, setCls] = useState<string>('placeable')
  const res = useAsync(() => api.setups(team, map, [cls], side, lastN), [team, map, cls, side, lastN])
  const setups = res.data?.sides[side]?.setups ?? []
  const rounds = res.data?.sides[side]?.rounds ?? 0
  const [selId, setSelId] = useState<string | null>(null)
  const sel = setups.find((s) => s.id === selId) ?? null
  const shown = useMemo(() => (sel ? [sel] : setups.filter((s) => {
    const c = (s.rate_agent ?? s.rate_side).confidence
    return c === 'high' || c === 'medium'
  }).slice(0, 8)), [sel, setups])

  return (
    <div className="workspace">
      <section className="col" aria-labelledby="ut-h">
        <div className="col-head"><h2 id="ut-h">Utility setups</h2><span className="ledger muted" style={{ fontSize: 11 }}>{rounds} {side === 'attacker' ? 'attack' : 'defense'} rounds</span></div>
        <div style={{ padding: '0 16px 10px', display: 'grid', gap: 8 }}>
          <div className="seg" role="group" aria-label="Side">
            {(['defender', 'attacker'] as const).map((s) => <button key={s} className="chip" aria-pressed={side === s} onClick={() => { setSide(s); setSelId(null) }}>{s === 'attacker' ? 'Attack' : 'Defense'}</button>)}
          </div>
          <div className="chips" role="group" aria-label="Utility class">
            {CLASSES.map(([k, l]) => <button key={k} className="chip" aria-pressed={cls === k} onClick={() => { setCls(k); setSelId(null) }}>{l}</button>)}
          </div>
        </div>
        <div className="col-scroll">
          {res.loading && [0, 1, 2].map((i) => <Skeleton key={i} h={90} style={{ margin: '0 10px 8px' }} />)}
          {!!res.error && <ErrorBox error={res.error} onRetry={res.reload} />}
          {res.data && setups.length === 0 && <Empty title="No repeated setup">No {cls} ability was used from the same spot in 3 or more rounds.</Empty>}
          {setups.map((s) => <SetupRow key={s.id} s={s} active={sel?.id === s.id} onClick={() => setSelId(sel?.id === s.id ? null : s.id)} />)}
        </div>
      </section>
      <section className="col" aria-label="Map">
        <div className="map-stage">
          <div className="map-toolbar"><span className="ledger muted" style={{ fontSize: 11 }}>{sel ? `${sel.ability_name.toUpperCase()} · ${sel.players[0]?.name ?? ''}` : setupsCaption(shown.length)}</span></div>
          <div className="map-frame" style={geom.data ? ({ aspectRatio: `${geom.data.width} / ${geom.data.height}`, '--ar': geom.data.width / geom.data.height } as React.CSSProperties) : undefined}>
            {geom.data ? (
              <MapView geom={geom.data}>
                {(p, cell) => shown.map((s) => {
                  const [cx, cy] = p(s.x, s.y)
                  const r = s.rate_agent ?? s.rate_side
                  return (
                    <g key={s.id} style={{ cursor: 'pointer' }} onClick={() => setSelId(s.id)}>
                      {s.points.map((pt, i) => { const [x, y] = p(pt.x, pt.y); return <circle key={i} cx={x} cy={y} r={1.5} fill={sideColor(s.side)} opacity={sel ? 0.6 : 0.3} /> })}
                      <circle cx={cx} cy={cy} r={Math.max(s.radius / cell, 3)} fill="none" stroke={sideColor(s.side)} strokeWidth={1.6}
                        strokeDasharray={r.confidence === 'high' ? undefined : '5 4'} vectorEffect="non-scaling-stroke" />
                      {s.aim.consistency > 0.3 && <Sightline p={p} wx={s.x} wy={s.y} dx={s.aim.x} dy={s.aim.y} lengthCm={s.position_is_device ? 500 : 1400} color="var(--accent)" width={sel ? 2.5 : 1.5}
                        confidence={s.aim.consistency > 0.85 ? 'high' : s.aim.consistency > 0.6 ? 'medium' : 'low'} />}
                      <text x={cx + Math.max(s.radius / cell, 3) + 2} y={cy + 1} style={{ font: `${Math.max(7, 260 / cell)}px var(--f-ledger)` }} fill="var(--ink)">{pct(r.p)}</text>
                    </g>
                  )
                })}
              </MapView>
            ) : geom.error ? <ErrorBox error={geom.error} /> : <Skeleton h={500} style={{ height: '100%' }} />}
          </div>
          <p className="map-caption">
            {cls === 'placeable' ? 'Placeable devices are set at the caster, so the marked spot approximates the device.' : 'For thrown utility the marked spot is where it was thrown from, and the ray is the aim. The landing point is not in the data and is not drawn.'}
          </p>
        </div>
      </section>
      <aside className="col" aria-label="Setup evidence">
        <div className="col-scroll">
          {sel ? <SetupDetail s={sel} onRound={(r) => onRound(r, sel.players[0]?.name)} /> : <Empty title="Select a setup">Its timing, aim, outcome association and the exact rounds appear here.</Empty>}
        </div>
      </aside>
    </div>
  )
}

/** The map caption when no setup is selected: the count in the right number (issue 57). */
export function setupsCaption(n: number): string {
  if (n === 0) return '0 MOST CONSISTENT SETUPS'
  return n === 1 ? '1 MOST CONSISTENT SETUP · CLICK IT TO ISOLATE' : `${n} MOST CONSISTENT SETUPS · CLICK ONE TO ISOLATE`
}

export function SetupRow({ s, active, onClick }: { s: Setup; active: boolean; onClick: () => void }) {
  const r = s.rate_agent ?? s.rate_side
  return (
    <button className="finding" aria-current={active} onClick={onClick}>
      <span className="kicker"><SideTag side={s.side} /> <span>{title(s.agent)} · {s.players[0]?.name}</span><ConfGlyph c={r.confidence} /></span>
      <CardTitle title={`${s.ability_name} · ${s.place}`} r={r} />
      <span className="meta-row"><RateBar r={r} baseline={s.baseline} label={s.ability_name} counts={s.rate_label_short} circles={{ radius: s.radius, area: s.area_baseline }} variant="card" /></span>
      <span className="foot-row"><Lift lift={s.lift} baseline={s.baseline} area={s.area_baseline} areaLift={s.area_lift} radius={s.radius} /><span className="ledger muted" style={{ fontSize: 11 }}>{clock(s.timing.median)}</span></span>
    </button>
  )
}

function SetupDetail({ s, onRound }: { s: Setup; onRound: (r: RoundRef) => void }) {
  const r = s.rate_agent ?? s.rate_side
  const o = s.outcome
  return (
    <div>
      <div className="panel">
        <h4>Setup</h4>
        <p className="statement">{s.players[0]?.name} ({title(s.agent)}) · {s.ability_name}: {r.k} of {r.n} {s.rate_label_short}.</p>
      </div>
      <div className="panel">
        <h4>Numbers</h4>
        <dl className="kv">
          <dt>Per agent-round</dt><dd>{s.rate_agent ? rateText(s.rate_agent) : '–'}</dd>
          <dt>Per side-round</dt><dd>{rateText(s.rate_side)}</dd>
          <dt>Games with it</dt><dd>{s.games_with} of {s.games_total}</dd>
          {s.baseline ? <LeagueRows baseline={s.baseline} radius={s.radius} area={s.area_baseline} /> : <><dt>League</dt><dd>–</dd></>}
          <dt>Timing</dt><dd>median {clock(s.timing.median)} · middle half {clockRange(s.timing.p25, s.timing.p75)}</dd>
          <dt>Buy phase</dt><dd>{pct(s.timing.buy_phase_share)} of casts</dd>
          <dt>Aim spread</dt><dd>R = {s.aim.consistency.toFixed(2)}</dd>
          <dt>Casters</dt><dd>{s.players.map((p) => `${p.name} (${p.casts})`).join(', ')}</dd>
        </dl>
      </div>
      <div className="panel">
        <h4>Round outcome association</h4>
        {o.win_with === undefined || o.win_without === undefined ? <p className="muted" style={{ margin: 0 }}>No rounds without the setup to compare.</p> : (
          <p style={{ margin: 0, fontSize: 13 }}>
            Rounds won with it: <b className="ledger">{pct(o.win_with)}</b> ({o.n_with}) vs without: <b className="ledger">{pct(o.win_without)}</b> ({o.n_without}).{' '}
            {o.diff === null
              ? <span className="muted">Fewer than 10 rounds on one side: too few to state a difference.</span>
              : <>Difference {pct(o.diff)} (95% CI {pct(o.lo)} to {pct(o.hi)}). <span className="muted">Correlation, not cause.</span></>}
          </p>
        )}
      </div>
      <div className="panel">
        <h4>Rounds ({roundsShown(s.evidence.length, s.evidence_total)})</h4>
        <ul className="rounds">
          {s.evidence.map((e) => (
            <li key={`${e.game_id}:${e.round_no}`}><button onClick={() => onRound(e)}><span>{e.date}</span><span>vs {e.opponent} · R{e.round_no}</span><span className={e.won ? 'won' : 'lost'}>{e.won ? 'WON' : 'LOST'}</span></button></li>
          ))}
        </ul>
      </div>
    </div>
  )
}
