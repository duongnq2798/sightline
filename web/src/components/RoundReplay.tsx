import { useEffect, useMemo, useRef, useState } from 'react'
import { api, type MapGeom, type RoundReplay as RR } from '../api'
import { clock, title } from '../format'
import { ErrorBox, Skeleton, sideColor } from './bits'
import { MapView, Sightline } from './MapView'

/** Evidence at the source: every event recorded in one round, replayed on the data-derived map. */
export function RoundReplay({ gameId, roundNo, geom, onClose, focusPlayer }: {
  gameId: string; roundNo: number; geom: MapGeom | null; onClose: () => void; focusPlayer?: string | null
}) {
  const [data, setData] = useState<RR | null>(null)
  const [err, setErr] = useState<unknown>(null)
  const [t, setT] = useState(0)
  const [playing, setPlaying] = useState(false)
  const closeRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    let alive = true
    setData(null); setErr(null)
    api.round(gameId, roundNo).then((d) => {
      if (!alive) return
      setData(d)
      setT(Math.max(...d.casts.map((c) => c.t).concat(d.kills.map((k) => k.t)).concat([0])))
    }).catch((e) => alive && setErr(e))
    return () => { alive = false }
  }, [gameId, roundNo])

  useEffect(() => { closeRef.current?.focus() }, [])
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  const range = useMemo(() => {
    if (!data) return [0, 100]
    const ts = data.casts.map((c) => c.t).concat(data.kills.map((k) => k.t), data.samples.map((s) => s.t))
    return [Math.floor(Math.min(0, ...ts)), Math.ceil(Math.max(10, ...ts))]
  }, [data])

  useEffect(() => {
    if (!playing) return
    const id = window.setInterval(() => {
      setT((v) => {
        if (v >= range[1]) { setPlaying(false); return range[1] }
        return v + 0.5
      })
    }, 50)
    return () => window.clearInterval(id)
  }, [playing, range])

  const log = useMemo(() => {
    if (!data) return []
    const items: { t: number; text: string; side: string }[] = []
    data.casts.forEach((c) => items.push({ t: c.t, side: c.side, text: `${c.player} · ${title(c.agent)} · ${c.ability_name}${c.precise ? '' : ' (2D)'}` }))
    data.kills.forEach((k) => items.push({ t: k.t, side: '', text: `${k.killer} ✕ ${k.victim}${k.weapon ? ` · ${k.weapon}` : ''}${k.opening ? ' · opening kill' : ''}` }))
    if (data.round.plant_t !== null) items.push({ t: data.round.plant_t, side: 'attacker', text: 'Spike planted' })
    return items.sort((a, b) => a.t - b.t)
  }, [data])

  const lastPos = useMemo(() => {
    const m = new Map<string, { x: number; y: number; side: string; t: number }>()
    data?.samples.forEach((s) => { if (s.t <= t) m.set(s.player_id, { x: s.x, y: s.y, side: s.side, t: s.t }) })
    return m
  }, [data, t])

  const r = data?.round
  return (
    <div className="modal-back" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="rr-title">
        <div className="modal-head">
          <div>
            <div className="ledger muted" style={{ fontSize: 11 }}>EVIDENCE · ROUND REPLAY</div>
            <h2 id="rr-title">
              {data ? `${data.game.team1_name} vs ${data.game.team2_name} · ${title(data.game.map)} · R${roundNo}` : `Round ${roundNo}`}
            </h2>
            {data && r && (
              <div className="ledger muted" style={{ fontSize: 12, marginTop: 4 }}>
                {data.game.date} · {data.game.event} · ATK {r.att_name} / DEF {r.def_name} · won by {r.winner_name} ({r.win_type})
              </div>
            )}
          </div>
          <button ref={closeRef} className="icon-btn" onClick={onClose} aria-label="Close round replay">✕</button>
        </div>
        {err ? <ErrorBox error={err} /> : !data || !geom ? <div style={{ padding: 16 }}><Skeleton h={420} /></div> : (
          <div className="modal-body">
            <div>
              <div className="map-frame" style={{ margin: 16, aspectRatio: `${geom.width} / ${geom.height}`, maxHeight: '62vh' }}>
                <MapView geom={geom} label={`Round ${roundNo} replay at ${clock(t)}`}>
                  {(p) => (
                    <g>
                      {data.casts.filter((c) => c.t <= t && c.t > t - 12).map((c, i) => {
                        const [x, y] = p(c.x, c.y)
                        return (
                          <g key={`c${i}`} opacity={0.35 + 0.65 * (1 - (t - c.t) / 12)}>
                            {c.view_x !== null && c.view_y !== null && <Sightline p={p} wx={c.x} wy={c.y} dx={c.view_x} dy={c.view_y} lengthCm={700} color={sideColor(c.side)} width={1.5} />}
                            <rect x={x - 3} y={y - 3} width={6} height={6} transform={`rotate(45 ${x} ${y})`} fill={sideColor(c.side)} />
                          </g>
                        )
                      })}
                      {data.kills.filter((k) => k.t <= t && k.victim_x !== null).map((k, i) => {
                        const [x, y] = p(k.victim_x!, k.victim_y!)
                        return <path key={`k${i}`} d={`M${x - 4},${y - 4} L${x + 4},${y + 4} M${x + 4},${y - 4} L${x - 4},${y + 4}`} stroke="var(--ink)" strokeWidth={2} vectorEffect="non-scaling-stroke" />
                      })}
                      {[...lastPos.entries()].map(([pid, s]) => {
                        const pl = data.players.find((q) => q.player_id === pid)
                        const dead = pl?.death_t !== null && pl?.death_t !== undefined && pl.death_t <= t
                        if (dead) return null
                        const [x, y] = p(s.x, s.y)
                        const fresh = t - s.t < 4
                        return (
                          <g key={pid} opacity={fresh ? 1 : 0.45}>
                            <circle cx={x} cy={y} r={4.5} fill={sideColor(s.side as 'attacker')} stroke="var(--surface)" strokeWidth={2} vectorEffect="non-scaling-stroke" />
                            <text x={x + 7} y={y + 3} style={{ font: '9px var(--f-ledger)' }} fill={focusPlayer && pl?.name === focusPlayer ? 'var(--accent)' : 'var(--ink-2)'}>{pl?.name}</text>
                          </g>
                        )
                      })}
                      {r && r.plant_x !== null && r.plant_t !== null && r.plant_t <= t && (() => {
                        const [x, y] = p(r.plant_x!, r.plant_y!)
                        return <circle cx={x} cy={y} r={7} fill="none" stroke="var(--atk)" strokeWidth={2} vectorEffect="non-scaling-stroke" />
                      })()}
                    </g>
                  )}
                </MapView>
              </div>
              <div className="scrub">
                <button className="icon-btn" onClick={() => { if (t >= range[1]) setT(range[0]); setPlaying((v) => !v) }} aria-label={playing ? 'Pause' : 'Play'}>
                  {playing ? '❚❚' : '▶'}
                </button>
                <input type="range" min={range[0]} max={range[1]} step={0.5} value={t} onChange={(e) => { setPlaying(false); setT(Number(e.target.value)) }} aria-label="Round time" />
                <span className="ledger" style={{ width: 74, textAlign: 'right' }}>{clock(t)}</span>
              </div>
              <p className="map-caption" style={{ padding: '0 16px 14px', margin: 0 }}>
                Dots = last recorded position (dimmed if older than 4 s). Diamonds and rays = ability casts and aim, last 12 s. ✕ = deaths.
                Positions exist only at recorded events; GRID does not ship continuous tracks.
              </p>
            </div>
            <div style={{ borderLeft: '1px solid var(--line)' }}>
              <div className="panel" style={{ paddingBottom: 6 }}><h4>Event log</h4></div>
              <ol className="log">
                {log.map((e, i) => (
                  <li key={i} className={e.t <= t ? (Math.abs(e.t - t) < 1.5 ? 'now' : 'past') : ''}>
                    <span style={{ color: e.side ? sideColor(e.side as 'attacker') : undefined }}>{clock(e.t)}</span>
                    <span>{e.text}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
