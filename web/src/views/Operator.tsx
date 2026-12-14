import { useState } from 'react'
import { api, type LastN, type MapGeom, type OpCluster, type Rate, type RoundRef, type Side } from '../api'
import { ConfGlyph, Empty, ErrorBox, RateBar, Skeleton, sideColor } from '../components/bits'
import { MapView } from '../components/MapView'
import { ci, clock, frac, pct, person, roundsShown, spawnAxis, title } from '../format'
import { useAsync, type Async } from '../hooks'

const ECON: [keyof import('../api').OpSide['by_economy'], string][] = [['pistol', 'Pistol'], ['eco', 'Eco'], ['half', 'Half buy'], ['full', 'Full buy']]

export function HBar({ label, r, color }: { label: string; r: Rate | null | undefined; color?: string }) {
  if (!r || r.n === 0) return (
    <div className="hbar"><span>{label}</span><div className="track" /><span className="val">no rounds</span></div>
  )
  return (
    <div className="hbar" aria-label={`${label}: ${pct(r.p)}, ${frac(r)} rounds, 95% interval ${ci(r)}`}>
      <span>{label}</span>
      <div className="track" aria-hidden="true">
        <div className="fill" style={{ width: `${r.p * 100}%`, background: color }} />
        <div className="ci" style={{ left: `${r.lo * 100}%`, width: `${(r.hi - r.lo) * 100}%` }} />
      </div>
      <span className="val">{pct(r.p)} · {frac(r)}<span className="ci-line">95% CI {ci(r)}</span></span>
    </div>
  )
}

export function Operator({ team, map, lastN, geom, onRound, selfScout = false }: {
  team: string; map: string; lastN: LastN; geom: Async<MapGeom>; onRound: (r: RoundRef, player?: string | null) => void; selfScout?: boolean
}) {
  const res = useAsync(() => api.operator(team, map, lastN), [team, map, lastN])
  const [side, setSide] = useState<Side>('defender')
  const [bucket, setBucket] = useState(0)
  const [sel, setSel] = useState<OpCluster | null>(null)
  const d = res.data?.sides[side]
  const b = d?.time_buckets[bucket]

  return (
    <div className="workspace">
      <section className="col" aria-labelledby="op-h">
        <div className="col-head"><h2 id="op-h">Operator profile</h2><span className="ledger muted" style={{ fontSize: 11 }}>{res.data?.games ?? '–'} games</span></div>
        <div className="seg" style={{ margin: '0 16px 12px' }} role="group" aria-label="Side">
          {(['defender', 'attacker'] as const).map((s) => <button key={s} className="chip" aria-pressed={side === s} onClick={() => { setSide(s); setSel(null) }}>{s === 'attacker' ? 'Attack' : 'Defense'}</button>)}
        </div>
        <div className="col-scroll" style={{ padding: '0 12px 16px', display: 'grid', gap: 12, alignContent: 'start' }}>
          {res.loading && [0, 1, 2].map((i) => <Skeleton key={i} h={120} />)}
          {!!res.error && <ErrorBox error={res.error} onRetry={res.reload} />}
          {res.data && !d && <Empty title="No rounds on this side">This team has no recorded {side === 'attacker' ? 'attack' : 'defense'} rounds on {map}.</Empty>}
          {d && (
            <>
              <div className="card">
                <h4>Rounds with an Operator</h4>
                <RateBar r={d.op_rate} label="Operator rounds" />
                <p className="muted" style={{ margin: '8px 0 0', fontSize: 12 }}>{d.op_rounds === d.op_rate.k ? `The map's spot rates count over these ${d.op_rounds} Operator rounds.` : `Bought by the end of the buy phase. With mid-round pickups, they held an Operator in ${d.op_rounds} rounds; the map's spot rates count over those ${d.op_rounds}.`}</p>
              </div>
              <div className="card">
                <h4>By economy</h4>
                {ECON.map(([k, l]) => <HBar key={k} label={l} r={d.by_economy[k]} color={sideColor(side)} />)}
                <p className="muted" style={{ margin: '8px 0 0', fontSize: 12 }}>Economy from the team's total loadout value at round start: eco under 6,000, half under 18,000.</p>
              </div>
              <div className="card">
                <h4>Who holds it</h4>
                {d.holders.length === 0 ? <p className="muted" style={{ margin: 0 }}>Nobody bought an Operator on this side.</p> : (
                  <table className="data">
                    <thead><tr><th>Player</th><th>Agent</th><th style={{ textAlign: 'right' }}>Rounds</th><th style={{ textAlign: 'right' }}>Share</th></tr></thead>
                    <tbody>
                      {d.holders.map((h) => (
                        <tr key={h.player_id}><td>{h.name}</td><td className="muted">{Object.entries(h.agents).sort((a, b) => b[1] - a[1]).map(([a]) => title(a)).slice(0, 2).join(', ')}</td><td className="num">{h.rounds}</td><td className="num">{h.rate ? <>{pct(h.rate.p)}<span className="ci-line">95% CI {ci(h.rate)}</span></> : pct(h.share)}</td></tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
              {d.aggression && (() => {
                const ag = d.aggression
                return (
                  <div className="card">
                    <h4>How far forward</h4>
                    {ag.percentile === null ? (
                      <p className="muted" style={{ margin: 0, fontSize: 13 }}>
                        No league ranking: it needs {ag.min_team_samples}+ positions for this team ({ag.samples} recorded) and at least {ag.min_league_teams} other teams with {ag.min_team_samples}+ positions each ({ag.league_teams} on this map and side).
                      </p>
                    ) : (
                      <>
                        <div className="gauge" role="img" aria-label={`Median Operator position further forward than ${Math.round(ag.percentile)}% of ${ag.league_teams} other teams`}>
                          <div className="league" style={{ left: '50%' }} />
                          <div className="mark" style={{ left: `calc(${ag.percentile}% - 1.5px)` }} />
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', font: '11px var(--f-ledger)', color: 'var(--muted)' }}><span>Passive</span><span>League median</span><span>Aggressive</span></div>
                        <p style={{ margin: '10px 0 0', fontSize: 13 }}>
                          {person(selfScout).Their} median Operator position is further forward than {Math.round(ag.percentile)}% of {ag.league_teams} other teams' medians on this side. <span className="muted">{ag.samples} positions; teams ranked need {ag.min_team_samples}+ positions.</span>
                        </p>
                      </>
                    )}
                  </div>
                )
              })()}
              <div className="card">
                <h4>Round outcome</h4>
                <HBar label="With OP" r={d.round_win.with_op} />
                <HBar label="Without" r={d.round_win.without_op} />
                <p className="muted" style={{ margin: '8px 0 0', fontSize: 12 }}>Round win rate. Correlation only: teams buy the Operator when their economy is already strong.</p>
              </div>
              {d.opening_kill_rate && (
                <div className="card">
                  <h4>Opening duels with the Operator</h4>
                  <p style={{ margin: 0, fontSize: 13 }}>{d.opening_kills} opening kills from {d.kills} Operator kills. Opening kill in <b className="ledger">{pct(d.opening_kill_rate.p)}</b> of Operator rounds ({frac(d.opening_kill_rate)}, 95% CI {ci(d.opening_kill_rate)}).</p>
                </div>
              )}
            </>
          )}
        </div>
      </section>

      <section className="col" aria-label="Map">
        <div className="map-stage">
          <div className="map-toolbar" style={{ display: 'flex', justifyContent: 'space-between', gap: 8, flexWrap: 'wrap' }}>
            <div className="bucket-tabs" role="tablist" aria-label="Round time">
              {d?.time_buckets.map((tb, i) => (
                <button key={tb.label} role="tab" aria-selected={bucket === i} className="chip" aria-pressed={bucket === i} onClick={() => { setBucket(i); setSel(null) }}
                  title={`${tb.rounds} of ${tb.op_rounds} Operator rounds have a recorded position in ${tb.label}`} aria-label={`${tb.label}: ${tb.rounds} of ${tb.op_rounds} Operator rounds have a recorded position`}>
                  {tb.label} <span className="n">{tb.rounds}</span>
                </button>
              ))}
            </div>
            <span className="ledger muted" style={{ fontSize: 11, alignSelf: 'center' }}>OPERATOR ENGAGEMENT POSITIONS</span>
          </div>
          <div className="map-frame" style={geom.data ? ({ aspectRatio: `${geom.data.width} / ${geom.data.height}`, '--ar': geom.data.width / geom.data.height } as React.CSSProperties) : undefined}>
            {geom.data ? (
              <MapView geom={geom.data} label={`Operator positions on ${map}, ${side === 'attacker' ? 'attack' : 'defense'}, ${b?.label ?? ''}`}>
                {(p, cell) => d && b && (
                  <>
                    {d.points.filter((pt) => pt.t >= b.from && pt.t < b.to).map((pt, i) => { const [x, y] = p(pt.x, pt.y); return <circle key={i} cx={x} cy={y} r={1.4} fill={sideColor(side)} opacity={0.35} /> })}
                    {d.deaths_with_op.filter((k) => k.t >= b.from && k.t < b.to).map((k, i) => { const [x, y] = p(k.x, k.y); return <g key={`d${i}`} stroke="var(--danger)" strokeWidth={1.2} vectorEffect="non-scaling-stroke"><line x1={x - 2} y1={y - 2} x2={x + 2} y2={y + 2} /><line x1={x - 2} y1={y + 2} x2={x + 2} y2={y - 2} /></g> })}
                    {b.clusters.map((c, i) => {
                      const [x, y] = p(c.x, c.y)
                      const active = sel === c
                      return (
                        <g key={i} style={{ cursor: 'pointer' }} onClick={() => setSel(c)} role="button" aria-label={`Spot ${i + 1}: fought here in ${c.rate.k} of ${c.rate.n} Operator rounds on this side (${pct(c.rate.p)}), ${b.label}`}>
                          <circle cx={x} cy={y} r={Math.max(c.radius / cell, 3)} fill="var(--accent-soft)" stroke="var(--accent)" strokeWidth={active ? 2.4 : 1.4}
                            strokeDasharray={c.rate.confidence === 'high' ? undefined : '5 4'} vectorEffect="non-scaling-stroke" />
                          <text x={x} y={y - Math.max(c.radius / cell, 3) - 2} textAnchor="middle" style={{ font: `${Math.max(7, 260 / cell)}px var(--f-ledger)` }} fill="var(--ink)">{c.rate.k}/{c.rate.n}</text>
                        </g>
                      )
                    })}
                  </>
                )}
              </MapView>
            ) : geom.error ? <ErrorBox error={geom.error} /> : <Skeleton h={500} style={{ height: '100%' }} />}
          </div>
          <div className="map-legend">
            <span><i className="swatch" style={{ background: sideColor(side) }} /> Operator holder position at an event</span>
            <span><svg width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="5" fill="none" stroke="var(--accent)" strokeWidth="1.6" /></svg> Repeated spot: Operator rounds fought there in this window, of all {d?.op_rounds ?? '–'} Operator rounds on this side</span>
            <span><svg width="10" height="10" aria-hidden="true" stroke="var(--danger)" strokeWidth="1.6"><line x1="1" y1="1" x2="9" y2="9" /><line x1="1" y1="9" x2="9" y2="1" /></svg> Died holding it</span>
          </div>
          {b && <p className="map-caption">{b.rounds} of {b.op_rounds} Operator rounds have a recorded position in {b.label}.</p>}
          <p className="map-caption">Positions are recorded when something happens (damage, kill, ability, plant), so they show where the Operator player fights, not a continuous path.</p>
        </div>
      </section>

      <aside className="col" aria-label="Operator evidence">
        <div className="col-scroll" style={{ padding: 12, display: 'grid', gap: 12, alignContent: 'start' }}>
          {sel ? (
            <>
              <div className="panel">
                <h4>Spot</h4>
                <p className="statement">{sel.players.map((p) => p.name).join(', ')} fought here with the Operator in {b?.label} in {sel.rate.k} of the {sel.rate.n} {side === 'attacker' ? 'attack' : 'defense'} rounds in which they held an Operator ({pct(sel.rate.p)}, 95% CI {ci(sel.rate)}).</p>
                <dl className="kv">
                  <dt>How often, at worst</dt><dd><ConfGlyph c={sel.rate.confidence} /></dd>
                  <dt>Where</dt><dd>{sel.place_detail}</dd>
                  <dt>Positions</dt><dd>{sel.samples}</dd>
                  <dt>Forwardness</dt><dd>{spawnAxis(sel.forwardness)}</dd>
                </dl>
              </div>
              <div className="panel">
                <h4>Rounds ({roundsShown(sel.evidence.length, sel.evidence_total)})</h4>
                <ul className="rounds">
                  {sel.evidence.map((e) => (
                    <li key={`${e.game_id}:${e.round_no}`}><button onClick={() => onRound(e, sel.players[0]?.name)}><span>{e.date}</span><span>vs {e.opponent} · R{e.round_no}</span><span className={e.won ? 'won' : 'lost'}>{e.won ? 'WON' : 'LOST'}</span></button></li>
                  ))}
                </ul>
              </div>
            </>
          ) : d ? (
            <>
              <div className="card">
                <h4>When fights happen</h4>
                <Histogram bins={d.engagement_histogram} color={sideColor(side)} />
              </div>
              <div className="card">
                <h4>Operator changes hands</h4>
                {d.possession_shifts.length === 0 ? <p className="muted" style={{ margin: 0 }}>No mid-round pickups recorded.</p> : (
                  <>
                  <p className="muted" style={{ margin: '0 0 6px', fontSize: 12 }}>{roundsShown(Math.min(12, d.possession_shifts.length), d.possession_shifts_total, 'pickups')}</p>
                  <ul className="rounds">
                    {d.possession_shifts.slice(0, 12).map((e) => (
                      <li key={`${e.game_id}:${e.round_no}:${e.player}`}><button onClick={() => onRound(e, e.player)}><span>{clock(e.t)}</span><span>{e.player} · vs {e.opponent} R{e.round_no}</span><span className={e.won ? 'won' : 'lost'}>{e.won ? 'WON' : 'LOST'}</span></button></li>
                    ))}
                  </ul>
                  </>
                )}
              </div>
              <Empty title="Pick a spot on the map">Each ring is a repeated Operator position. Its rounds and holders appear here.</Empty>
            </>
          ) : null}
        </div>
      </aside>
    </div>
  )
}

function Histogram({ bins, color }: { bins: { t: number; samples: number }[]; color: string }) {
  if (!bins.length) return <p className="muted" style={{ margin: 0 }}>No positions recorded.</p>
  const max = Math.max(...bins.map((b) => b.samples), 1)
  const W = 300, H = 90, bw = W / bins.length
  const peak = bins.reduce((a, b) => (b.samples > a.samples ? b : a))
  return (
    <figure style={{ margin: 0 }}>
      <svg viewBox={`0 0 ${W} ${H + 16}`} width="100%" role="img" aria-label={`Operator engagements by round time; most at ${clock(peak.t)}`}>
        {bins.map((b, i) => {
          const h = (b.samples / max) * H
          return <rect key={i} x={i * bw + 1} y={H - h} width={Math.max(bw - 2, 1)} height={h} rx={2} fill={color} opacity={0.85}><title>{clock(b.t)}: {b.samples} positions</title></rect>
        })}
        <line x1={0} y1={H} x2={W} y2={H} stroke="var(--line-strong)" />
        {[0, 30, 60, 90].map((s) => {
          const i = bins.findIndex((b) => b.t >= s)
          return i < 0 ? null : <text key={s} x={i * bw} y={H + 12} style={{ font: '9px var(--f-ledger)' }} fill="var(--muted)">{clock(s)}</text>
        })}
      </svg>
      <figcaption className="muted" style={{ fontSize: 12 }}>Most Operator engagements happen around {clock(peak.t)}.</figcaption>
    </figure>
  )
}
