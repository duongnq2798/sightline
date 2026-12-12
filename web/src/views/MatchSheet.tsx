import { api, type Finding } from '../api'
import { ConfGlyph, Empty, PinIcon, SideTag, Skeleton } from '../components/bits'
import { FindingLayer } from '../components/FindingViews'
import { MapView } from '../components/MapView'
import { ci, frac, pct, title } from '../format'
import { useAsync } from '../hooks'

export interface PinnedItem { finding: Finding; team: string; teamName: string; map: string; selfScout: boolean; pinnedAt: string }

function MiniMap({ f, map }: { f: Finding; map: string }) {
  const g = useAsync(() => api.map(map), [map])
  if (!g.data) return <Skeleton h={220} style={{ height: '100%', borderRadius: 0 }} />
  return (
    <MapView geom={g.data} showSpawns={false} label={`${f.title} on ${map}`}>
      {(p, cell) => <FindingLayer f={f} p={p} cell={cell} geom={g.data!} />}
    </MapView>
  )
}

/** The players' copy: plain words, one call per finding, printable on one or two pages. */
export function MatchSheet({ items, unpin, clear, built, source }: {
  items: PinnedItem[]; unpin: (id: string) => void; clear: () => void; built: string | null; source: 'starter' | 'own'
}) {
  if (items.length === 0) return (
    <div className="sheet">
      <Empty title="The match sheet is empty">
        Pin findings with <span style={{ display: 'inline-flex', verticalAlign: 'middle' }}><PinIcon filled={false} /></span> on the Tendencies board.
        They land here as a one-page brief for the players, with the evidence printed under each call.
      </Empty>
    </div>
  )
  const teams = [...new Set(items.map((i) => i.teamName))]
  const maps = [...new Set(items.map((i) => i.map))]
  const self = items.every((i) => i.selfScout)
  return (
    <article className="sheet" aria-labelledby="sheet-h">
      <header className="sheet-head">
        <div>
          <div className="ledger muted" style={{ fontSize: 11, marginBottom: 8 }}>SIGHTLINE · MATCH SHEET · {maps.map((m) => m.toUpperCase()).join(' / ')}</div>
          <h1 id="sheet-h">{self ? `Our tells · ${teams.join(', ')}` : `vs ${teams.join(', ')}`}</h1>
        </div>
        <div className="no-print" style={{ display: 'flex', gap: 8 }}>
          <button className="btn" onClick={clear}>Clear sheet</button>
          <button className="btn primary" onClick={() => window.print()}>Print</button>
        </div>
      </header>
      <p className="muted" style={{ margin: '12px 0 4px', fontSize: 13 }}>
        {self ? 'Habits an opponent could read from your recorded games, and what to vary.' : 'What they repeat, how often, and the call that answers it.'} Every line comes from official GRID match data; the numbers under each call say how sure it is.
      </p>
      {items.map(({ finding: f, map }, idx) => (
        <section className="sheet-item" key={f.id} aria-labelledby={`si-${idx}`}>
          <div className="mini">{<MiniMap f={f} map={map} />}</div>
          <div>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 6, flexWrap: 'wrap' }}>
              <span className="ledger muted" style={{ fontSize: 12 }}>{String(idx + 1).padStart(2, '0')}</span>
              <SideTag side={f.side} />
              <span className="ledger muted" style={{ fontSize: 11, textTransform: 'uppercase' }}>{map}</span>
              <button className="icon-btn no-print" style={{ marginLeft: 'auto' }} onClick={() => unpin(f.id)} aria-label={`Remove “${f.title}” from the sheet`} title="Remove from sheet"><PinIcon filled /></button>
            </div>
            <h3 id={`si-${idx}`}>{f.title}</h3>
            <p style={{ margin: '0 0 8px' }}>{f.statement}</p>
            {(self ? f.self_scout_note : f.counter) && (
              <p className="counter" style={{ margin: '0 0 8px' }}><b>{self ? 'Vary it: ' : 'Call: '}</b>{self ? f.self_scout_note : f.counter}</p>
            )}
            <p className="ledger muted" style={{ margin: 0, fontSize: 11, display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
              <ConfGlyph c={f.rate.confidence} />
              <span>{frac(f.rate)} {f.rate_label} · {pct(f.rate.p)} · 95% CI {ci(f.rate)}</span>
              {f.baseline && f.baseline.n > 0 && <span>league {pct(f.baseline.p)}</span>}
              {f.player && <span>{f.player}{f.agent ? ` (${title(f.agent)})` : ''}</span>}
            </p>
          </div>
        </section>
      ))}
      <footer className="ledger muted" style={{ fontSize: 11, marginTop: 14 }}>
        Source: {source === 'own' ? 'GRID VALORANT series files supplied by your team' : 'official GRID VALORANT data (Cloud9 × JetBrains hackathon release)'}{built ? ` · analysis built ${built.slice(0, 10)}` : ''} · Patterns are associations in past games, not predictions.
      </footer>
    </article>
  )
}
