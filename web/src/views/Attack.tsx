import { useState } from 'react'
import { api, type LastN, type Economy, type MapGeom, type RoundRef } from '../api'
import { Empty, ErrorBox, Skeleton } from '../components/bits'
import { MapView } from '../components/MapView'
import { ci, clock, frac, pct, person, roundsShown } from '../format'
import { useAsync, type Async } from '../hooks'
import { HBar } from './Operator'

const ECON_LABEL: Record<Economy, string> = { pistol: 'Pistol', eco: 'Eco', half: 'Half buy', full: 'Full buy' }
const ECONS = Object.keys(ECON_LABEL) as Economy[]

/** The site marks on the Attack map (SELF_REVIEW issue 57): one size for every site (the mean cluster radius, at
 *  least 6 px), so a wide plant cluster is not drawn as a larger share; the shading follows the plant share, which is
 *  printed under each site. */
export function siteMarks(sites: { id: string; radius: number }[], shares: Record<string, number>, cell: number) {
  const mean = sites.length ? sites.reduce((a, s) => a + s.radius, 0) / sites.length : 0
  const r = Math.max(mean / cell, 6)
  return sites.map((s) => ({ id: s.id, r, opacity: 0.08 + (shares[s.id] ?? 0) * 0.55 }))
}

export function Attack({ team, map, lastN, geom, onRound, selfScout = false }: {
  team: string; map: string; lastN: LastN; geom: Async<MapGeom>; onRound: (r: RoundRef) => void; selfScout?: boolean
}) {
  const w = person(selfScout)
  const res = useAsync(() => api.attack(team, map, lastN), [team, map, lastN])
  const [picked, setEcon] = useState<Economy>('full')
  const [site, setSite] = useState<string | null>(null)
  const a = res.data
  const econKeys = a ? ECONS.filter((k) => a.by_economy[k]) : []
  const econ: Economy = a && !a.by_economy[picked] && econKeys.length ? econKeys[0] : picked
  const cur = a?.by_economy[econ]

  return (
    <div className="workspace">
      <section className="col" aria-labelledby="at-h">
        <div className="col-head"><h2 id="at-h">Where {w.they} hit</h2><span className="ledger muted" style={{ fontSize: 11 }}>{a?.rounds ?? '–'} attack rounds</span></div>
        <div className="seg" style={{ margin: '0 16px 12px' }} role="group" aria-label="Economy">
          {econKeys.map((k) => <button key={k} className="chip" aria-pressed={econ === k} onClick={() => setEcon(k)}>{ECON_LABEL[k]} <span className="n">{a!.by_economy[k]!.rounds}</span></button>)}
        </div>
        <div className="col-scroll" style={{ padding: '0 12px 16px', display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 12, alignContent: 'start' }}>
          {res.loading && [0, 1].map((i) => <Skeleton key={i} h={140} />)}
          {!!res.error && <ErrorBox error={res.error} onRetry={res.reload} />}
          {a && a.rounds === 0 && <Empty title="No attack rounds">This team has no recorded attack rounds on {map}.</Empty>}
          {cur && (
            <>
              <div className="card">
                <h4>Plant site · {ECON_LABEL[econ]}</h4>
                {a!.sites.map((s) => <HBar key={s.id} label={`Site ${s.label}`} r={cur.sites[s.id]} color="var(--atk)" />)}
                <table className="data" style={{ marginTop: 8 }}>
                  <thead><tr><th>Site</th><th style={{ textAlign: 'right' }}>{w.Them}</th><th style={{ textAlign: 'right' }}>Chance</th><th style={{ textAlign: 'right' }}>League</th><th style={{ textAlign: 'right' }}>Lean</th></tr></thead>
                  <tbody>
                    {a!.sites.map((s) => {
                      const lg = cur.league[s.id]
                      return <tr key={s.id}><td>{s.label}</td><td className="num">{cur.sites[s.id] ? <>{pct(cur.sites[s.id].p)} ({frac(cur.sites[s.id])})<span className="ci-line">95% CI {ci(cur.sites[s.id])}</span></> : '–'}</td><td className="num">{pct(cur.chance)}</td>
                        <td className="num">{lg ? `${pct(lg.p)} (${lg.k}/${lg.n})` : 'too few'}</td><td className="num">{cur.leans.includes(s.id) ? 'yes' : '–'}</td></tr>
                    })}
                  </tbody>
                </table>
                <p className="muted" style={{ margin: '8px 0 0', fontSize: 12 }}>
                  Share of {w.their} plants by site. {cur.planted} of {cur.rounds} rounds planted; {cur.no_plant} without a plant.
                  A lean needs at least 6 plants from 3 games and a lower bound above both chance and the league's share in {ECON_LABEL[econ].toLowerCase()} rounds{cur.tests ? `, corrected for the ${cur.tests} economy-site cells tested` : ''}.
                </p>
              </div>
              <div className="card">
                <h4>Predictability</h4>
                {cur.predictability === null ? <p className="muted" style={{ margin: 0 }}>No plants in these rounds.</p> : (
                  <>
                    <div className="gauge" role="img" aria-label={`Site choice predictability ${pct(cur.predictability)}`}>
                      <div className="mark" style={{ left: `calc(${cur.predictability * 100}% - 1.5px)` }} />
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', font: '11px var(--f-ledger)', color: 'var(--muted)' }}><span>Spread evenly</span><span>Always the same site</span></div>
                    <p style={{ margin: '10px 0 0', fontSize: 13 }}>{pct(cur.predictability)} predictable: one minus the normalised entropy of {w.their} plant-site choice.</p>
                  </>
                )}
              </div>
              <div className="card">
                <h4>Round win by outcome</h4>
                {a!.sites.map((s) => <HBar key={s.id} label={`Site ${s.label}`} r={cur.site_win[s.id]} />)}
                <HBar label="No plant" r={cur.site_win.no_plant} />
              </div>
              <div className="card">
                <h4>Plant timing · {ECON_LABEL[econ]}</h4>
                <table className="data">
                  <thead><tr><th>Site</th><th style={{ textAlign: 'right' }}>Median</th><th style={{ textAlign: 'right' }}>Middle half</th><th style={{ textAlign: 'right' }}>Plants</th></tr></thead>
                  <tbody>
                    {a!.sites.filter((s) => cur.plant_timing[s.id]).map((s) => {
                      const t = cur.plant_timing[s.id]
                      return <tr key={s.id} className="clickable" aria-selected={site === s.id} onClick={() => setSite(s.id)}><td>{s.label}</td><td className="num">{clock(t.median)}</td><td className="num">{clock(t.p25)}–{clock(t.p75)}</td><td className="num">{t.n}</td></tr>
                    })}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      </section>

      <section className="col" aria-label="Map">
        <div className="map-stage">
          <div className="map-toolbar"><span className="ledger muted" style={{ fontSize: 11 }}>PLANT SHARE BY SITE · {ECON_LABEL[econ].toUpperCase()} · CLICK A SITE</span></div>
          <div className="map-frame" style={geom.data ? ({ aspectRatio: `${geom.data.width} / ${geom.data.height}`, '--ar': geom.data.width / geom.data.height } as React.CSSProperties) : undefined}>
            {geom.data ? (
              <MapView geom={geom.data} showSites={false} label={`Plant share by site on ${map}`}>
                {(p, cell) => {
                  const shares = Object.fromEntries(Object.entries(cur?.sites ?? {}).map(([id, r]) => [id, r.p]))
                  const marks = siteMarks(geom.data!.sites, shares, cell)
                  return geom.data!.sites.map((s, i) => {
                  const [x, y] = p(s.x, s.y)
                  const share = shares[s.id] ?? 0
                  const { r: rad, opacity } = marks[i]
                  return (
                    <g key={s.id} style={{ cursor: 'pointer' }} onClick={() => setSite(s.id)} role="button" aria-label={`Site ${s.label}: ${pct(share)} of plants`}>
                      <circle cx={x} cy={y} r={rad} fill="var(--atk)" opacity={opacity} />
                      <circle cx={x} cy={y} r={rad} fill="none" stroke={site === s.id ? 'var(--accent)' : 'var(--atk)'} strokeWidth={site === s.id ? 2.4 : 1.4} vectorEffect="non-scaling-stroke" />
                      <text x={x} y={y - 1} textAnchor="middle" style={{ font: `600 ${Math.max(10, 520 / cell)}px var(--f-proclaim)` }} fill="var(--ink)">{s.label}</text>
                      <text x={x} y={y + Math.max(9, 420 / cell)} textAnchor="middle" style={{ font: `${Math.max(8, 300 / cell)}px var(--f-ledger)` }} fill="var(--ink)">{pct(share)}</text>
                    </g>
                  )
                  })
                }}
              </MapView>
            ) : geom.error ? <ErrorBox error={geom.error} /> : <Skeleton h={500} style={{ height: '100%' }} />}
          </div>
          <p className="map-caption">Every site is drawn the same size; its shading and the printed figure give the share of plants. Sites are clusters of every spike plant recorded on this map. GRID does not name them; each takes the letter of the nearest published site callout within 25 m (valorant-api.com, unofficial), and keeps its number otherwise.</p>
        </div>
      </section>

      <aside className="col" aria-label="Plant evidence">
        <div className="col-scroll" style={{ padding: 12 }}>
          {site && cur ? (
            <div className="panel">
              <h4>{ECON_LABEL[econ]} plants on {site} ({roundsShown(cur.evidence[site]?.length ?? 0, cur.evidence_total[site])})</h4>
              <ul className="rounds">
                {(cur.evidence[site] ?? []).map((e) => (
                  <li key={`${e.game_id}:${e.round_no}`}><button onClick={() => onRound(e)}><span>{e.date}</span><span>vs {e.opponent} · R{e.round_no}</span><span className={e.won ? 'won' : 'lost'}>{e.won ? 'WON' : 'LOST'}</span></button></li>
                ))}
              </ul>
            </div>
          ) : <Empty title="Pick a site">Every round {w.they} planted there opens as a replay.</Empty>}
        </div>
      </aside>
    </div>
  )
}
