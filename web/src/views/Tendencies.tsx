import { useEffect, useMemo, useState } from 'react'
import type { Finding, MapGeom, RoundRef, Side } from '../api'
import { Empty, ErrorBox, Skeleton } from '../components/bits'
import { EvidencePanel, FindingCard, FindingLayer } from '../components/FindingViews'
import { MapView } from '../components/MapView'
import type { Async } from '../hooks'

export function Tendencies({ findings, geom, pinned, togglePin, onRound, selfScout, teamName, mapName }: {
  findings: Async<{ findings: Finding[] }>; geom: Async<MapGeom>
  pinned: string[]; togglePin: (f: Finding) => void; onRound: (r: RoundRef, player?: string | null) => void
  selfScout: boolean; teamName: string; mapName: string
}) {
  const [side, setSide] = useState<Side | 'all'>('all')
  const [kind, setKind] = useState<'all' | 'utility' | 'operator' | 'attack' | 'duels'>('all')
  const list = useMemo(() => (findings.data?.findings ?? []).filter((f) =>
    (side === 'all' || f.side === side) &&
    (kind === 'all' || (kind === 'utility' && f.kind === 'utility_setup') || (kind === 'operator' && f.kind.startsWith('operator')) || (kind === 'attack' && f.kind === 'attack_site') || (kind === 'duels' && f.kind === 'opening_duel'))
  ), [findings.data, side, kind])
  const [selId, setSelId] = useState<string | null>(null)
  useEffect(() => { setSelId(null) }, [findings.data])
  const sel = list.find((f) => f.id === selId) ?? list[0] ?? null

  return (
    <div className="workspace">
      <section className="col" aria-labelledby="tb-h">
        <div className="col-head">
          <h2 id="tb-h">{selfScout ? 'Your tells' : 'Tendency board'}</h2>
          <span className="ledger muted" style={{ fontSize: 11 }}>{list.length} findings · ranked by evidence</span>
        </div>
        <div className="seg" style={{ margin: '0 16px 8px' }} role="group" aria-label="Filter by side">
          {(['all', 'attacker', 'defender'] as const).map((s) => (
            <button key={s} className="chip" aria-pressed={side === s} onClick={() => setSide(s)}>{s === 'all' ? 'Both sides' : s === 'attacker' ? 'Attack' : 'Defense'}</button>
          ))}
        </div>
        <div className="seg" style={{ margin: '0 16px 12px' }} role="group" aria-label="Filter by kind">
          {(['all', 'utility', 'operator', 'attack', 'duels'] as const).map((k) => (
            <button key={k} className="chip" aria-pressed={kind === k} onClick={() => setKind(k)}>{k === 'all' ? 'All' : k[0].toUpperCase() + k.slice(1)}</button>
          ))}
        </div>
        <div className="col-scroll">
          {findings.loading && (
            <>
              <div className="computing" role="status">Analysing every {teamName} round on {mapName}: clustering casts, computing league baselines…</div>
              {[0, 1, 2, 3].map((i) => <Skeleton key={i} h={150} style={{ margin: '0 10px 8px' }} />)}
            </>
          )}
          {!!findings.error && <ErrorBox error={findings.error} onRetry={findings.reload} />}
          {findings.data && list.length === 0 && (
            <Empty title="No tendency clears the evidence bar">
              Sightline only shows patterns seen in at least 4 rounds from at least 3 games and, even at the low end of the 95% interval, in at least a quarter of them. Try another map, both sides, or a team with more games on {mapName}.
            </Empty>
          )}
          {list.map((f) => (
            <FindingCard key={f.id} f={f} active={sel?.id === f.id} pinned={pinned.includes(f.id)} onSelect={() => setSelId(f.id)} onPin={() => togglePin(f)} />
          ))}
        </div>
      </section>

      <section className="col" aria-label="Map">
        <div className="map-stage">
          <div className="map-toolbar">
            <span className="ledger muted" style={{ fontSize: 11 }}>
              {sel ? `SHOWING · ${sel.title.toUpperCase()}` : 'DATA-DERIVED FLOOR PLAN'}
            </span>
          </div>
          <div className="map-frame" style={geom.data ? ({ aspectRatio: `${geom.data.width} / ${geom.data.height}`, '--ar': geom.data.width / geom.data.height } as React.CSSProperties) : undefined}>
            {geom.loading && <Skeleton h={600} style={{ height: '100%', borderRadius: 0 }} />}
            {!!geom.error && <ErrorBox error={geom.error} onRetry={geom.reload} />}
            {geom.data && (
              <MapView geom={geom.data} label={sel ? `${sel.title}: ${sel.statement}` : undefined}>
                {(p, cell) => sel && <FindingLayer f={sel} p={p} cell={cell} geom={geom.data!} />}
              </MapView>
            )}
          </div>
          <div className="map-legend">
            <span><i className="swatch" style={{ background: 'var(--atk)' }} /> Attack casts</span>
            <span><i className="swatch" style={{ background: 'var(--def)' }} /> Defense casts</span>
            <span><svg width="22" height="8" aria-hidden="true"><line x1="1" y1="4" x2="21" y2="4" stroke="var(--accent)" strokeWidth="2" /></svg> Mean aim (sightline)</span>
            <span><svg width="22" height="8" aria-hidden="true"><line x1="1" y1="4" x2="21" y2="4" stroke="var(--ink-2)" strokeWidth="2" strokeDasharray="5 4" /></svg> Dashed ring: not in most rounds</span>
          </div>
          {geom.data && (
            <p className="map-caption">
              Floor plan reconstructed from {geom.data.points.toLocaleString()} recorded positions. Sites are spike-plant clusters; letters and place names come from a published callout table (valorant-api.com, unofficial), since GRID does not name them.
            </p>
          )}
        </div>
      </section>

      <aside className="col" aria-label="Evidence">
        <div className="col-scroll">
          {sel ? <EvidencePanel f={sel} selfScout={selfScout} onRound={(r) => onRound(r, sel.player)} /> : !findings.loading && (
            <Empty title="Pick a finding">Its evidence (counts, interval, league baseline and the exact rounds) appears here.</Empty>
          )}
        </div>
      </aside>
    </div>
  )
}
