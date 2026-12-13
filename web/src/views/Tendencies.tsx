import { useEffect, useMemo, useState } from 'react'
import type { Finding, FindingsResult, LeagueSummary, MapGeom, RoundRef, Side } from '../api'
import { Empty, ErrorBox, Skeleton } from '../components/bits'
import { EvidencePanel, FindingCard, FindingLayer, MapLegend } from '../components/FindingViews'
import { MapView } from '../components/MapView'
import type { Async } from '../hooks'

export function Tendencies({ findings, geom, isPinned, togglePin, onRound, selfScout, teamName, mapName }: {
  findings: Async<FindingsResult>; geom: Async<MapGeom>
  isPinned: (f: Finding) => boolean; togglePin: (f: Finding) => void; onRound: (r: RoundRef, player?: string | null) => void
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
              Every finding needs at least 3 games, and each kind has its own bar. A utility setup: at least 4 rounds and, even at the low end of the 95% interval, a quarter of the rounds it is counted over. An early Operator spot: at least 3 rounds and the same quarter. Operator usage: at least 4 Operator rounds, with no floor on the rate. Operator position: a 95% interval for its median clear of the league's. A site lean: 6 plants in that buy and a corrected lower bound above both chance and the league. An opening-duel spot: 6 rounds and above other teams' rate after a correction for every area tested, so it can be a minority of rounds. Try another map, both sides, or a team with more games on {mapName}.
            </Empty>
          )}
          {list.map((f) => (
            <FindingCard key={f.id} f={f} active={sel?.id === f.id} pinned={isPinned(f)} onSelect={() => setSelId(f.id)} onPin={() => togglePin(f)} />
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
          <MapLegend f={sel} />
          {geom.data && (
            <p className="map-caption">
              Floor plan reconstructed from {geom.data.points.toLocaleString()} recorded positions. Sites are spike-plant clusters; letters and place names come from a published callout table (valorant-api.com, unofficial), since GRID does not name them.
            </p>
          )}
        </div>
      </section>

      <aside className="col" aria-label="Evidence">
        <div className="col-scroll">
          {/* In the evidence column, not above the board: the board must keep four cards in view at 1440x900 (issue 45),
              and this column scrolls on its own (issue 50). */}
          {findings.data?.summary && <LeagueSummaryPanel s={findings.data.summary} onPick={(id) => { setSide('all'); setKind('all'); setSelId(id) }} />}
          {sel ? <EvidencePanel f={sel} selfScout={selfScout} onRound={(r) => onRound(r, sel.player)} /> : !findings.loading && (
            <Empty title="Pick a finding">Its evidence (counts, interval, league baseline and the exact rounds) appears here.</Empty>
          )}
        </div>
      </aside>
    </div>
  )
}

/** What differs from the league on this map (issue 50): lines chosen and worded in the analysis; a line selects its
 *  finding on the board. */
export function LeagueSummaryPanel({ s, onPick }: { s: LeagueSummary; onPick: (id: string) => void }) {
  return (
    <div className="panel league-summary">
      <h4 title={s.rule}>Differs from the league here</h4>
      {s.lines.length === 0 ? <p className="muted" style={{ margin: 0, fontSize: 13 }}>{s.empty}</p> : (
        <ul>
          {s.lines.map((l) => (
            <li key={l.id}><button className="linklike" onClick={() => onPick(l.id)}><b>{l.title}</b> <span className="ledger">{l.text}</span></button></li>
          ))}
        </ul>
      )}
    </div>
  )
}
