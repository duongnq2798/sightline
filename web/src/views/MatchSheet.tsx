import { Component, type ReactNode } from 'react'
import { api, type Finding } from '../api'
import { ConfGlyph, Empty, leagueCounts, Lift, PinIcon, SideTag, Skeleton } from '../components/bits'
import { FindingLayer } from '../components/FindingViews'
import { MapView } from '../components/MapView'
import { ci, frac, pct, selfScoutLead, title } from '../format'
import { useAsync } from '../hooks'
import { keyOf, pinState, scopeKey, scopeLabel, type Analysis, type Pin } from '../pins'

function MiniMap({ f, map }: { f: Finding; map: string }) {
  const g = useAsync(() => api.map(map), [map])
  if (!g.data) return <Skeleton h={220} style={{ height: '100%', borderRadius: 0 }} />
  return (
    <MapView geom={g.data} showSpawns={false} label={`${f.title} on ${map}`}>
      {(p, cell) => <FindingLayer f={f} p={p} cell={cell} geom={g.data!} />}
    </MapView>
  )
}

/** One sheet item that fails to render shows a removable note instead of blanking the app. */
export class PinBoundary extends Component<{ children: ReactNode; onRemove: () => void }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  render() {
    if (!this.state.failed) return this.props.children
    return (
      <section className="sheet-item" role="note">
        <div />
        <div>
          <p style={{ margin: '0 0 8px' }}>This pinned finding could not be shown: it was stored by an older version of Sightline.</p>
          <button className="btn no-print" onClick={this.props.onRemove}>Remove it from the sheet</button>
        </div>
      </section>
    )
  }
}

const day = (iso: string) => (iso ? iso.slice(0, 10) : 'an unknown date')

function ItemHead({ idx, f, p, onRemove }: { idx: number; f: Finding; p: Pin; onRemove: () => void }) {
  const scope = scopeLabel(p.lastN)
  return (
    <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 6, flexWrap: 'wrap' }}>
      <span className="ledger muted" style={{ fontSize: 12 }}>{String(idx + 1).padStart(2, '0')}</span>
      <SideTag side={f.side} />
      <span className="ledger muted" style={{ fontSize: 11, textTransform: 'uppercase' }}>{p.map}</span>
      {scope && <span className="ledger muted sheet-scope" style={{ fontSize: 11, textTransform: 'uppercase' }}>{scope}</span>}
      <button className="icon-btn no-print" style={{ marginLeft: 'auto' }} onClick={onRemove} aria-label={`Remove “${f.title}” from the sheet`} title="Remove from sheet"><PinIcon filled /></button>
    </div>
  )
}

function SheetItem({ p, idx, self, analysis, failed, onRemove }: {
  p: Pin; idx: number; self: boolean; analysis: Analysis; failed: boolean; onRemove: () => void
}) {
  const f = p.finding
  const state = pinState(p, analysis)
  if (state !== 'current') return (
    <section className="sheet-item pin-note" aria-labelledby={`si-${idx}`}>
      <div />
      <div>
        <ItemHead idx={idx} f={f} p={p} onRemove={onRemove} />
        <h3 id={`si-${idx}`}>{f.title}</h3>
        <p className="muted" style={{ margin: 0 }}>
          {state === 'missing'
            ? `No longer a finding in the current analysis (pinned ${day(p.pinnedAt)}). Its old numbers are not printed; remove it from the sheet.`
            : failed
              ? `Pinned ${day(p.pinnedAt)} under an older analysis, and the current one could not be loaded, so its old numbers are not printed. Reload the page to try again, or remove it.`
              : 'Updating to the current analysis…'}
        </p>
      </div>
    </section>
  )
  return (
    <section className="sheet-item" aria-labelledby={`si-${idx}`}>
      <div className="mini">{<MiniMap f={f} map={p.map} />}</div>
      <div>
        <ItemHead idx={idx} f={f} p={p} onRemove={onRemove} />
        <h3 id={`si-${idx}`}>{f.title}</h3>
        <p style={{ margin: '0 0 8px' }}>{f.statement}</p>
        {(self ? f.self_scout_note : f.counter) && (
          <p className="counter" style={{ margin: '0 0 8px' }}><b>{self ? `${selfScoutLead(f.self_scout_kind)}: ` : 'Call: '}</b>{self ? f.self_scout_note : f.counter}</p>
        )}
        <p className="ledger muted" style={{ margin: 0, fontSize: 11, display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
          <ConfGlyph c={f.rate.confidence} />
          <span>{frac(f.rate)} {f.rate_label} · {pct(f.rate.p)} · 95% CI {ci(f.rate)}</span>
          {f.baseline && f.baseline.n > 0 && <span className="sheet-league">{leagueCounts(f.baseline, f.layer.type === 'setup' ? { radius: f.layer.setup.radius, area: f.area_baseline } : null)}</span>}
          <Lift lift={f.lift} baseline={f.baseline} area={f.area_baseline} areaLift={f.area_lift} radius={f.layer.type === 'setup' ? f.layer.setup.radius : undefined} />
          {f.player && <span>{f.player}{f.agent ? ` (${title(f.agent)})` : ''}</span>}
        </p>
        {p.legacy && <p className="muted" style={{ margin: '6px 0 0', fontSize: 11 }}>Pinned before the Games scope was recorded; shown for all games.</p>}
      </div>
    </section>
  )
}

/** The players' copy: plain words, one call per finding, printable on one or two pages. */
export function MatchSheet({ items, unpin, clear, analysis, source, dropped = 0, failedScopes = [] }: {
  items: Pin[]; unpin: (key: string) => void; clear: () => void; analysis: Analysis; source: 'starter' | 'own'
  /** Stored pins that failed the shape check and were removed when the app loaded. */
  dropped?: number
  /** Scopes (pins.scopeKey) whose current findings could not be fetched. */
  failedScopes?: string[]
}) {
  const droppedNote = dropped > 0 && (
    <p className="muted no-print" role="status" style={{ margin: '12px 0 0', fontSize: 13 }}>
      {dropped === 1 ? '1 stored pin' : `${dropped} stored pins`} could not be read (saved by an older version of Sightline) and {dropped === 1 ? 'was' : 'were'} removed.
    </p>
  )
  if (items.length === 0) return (
    <div className="sheet">
      <Empty title="The match sheet is empty">
        Pin findings with <span style={{ display: 'inline-flex', verticalAlign: 'middle' }}><PinIcon filled={false} /></span> on the Tendencies board.
        They land here as a one-page brief for the players, with the evidence printed under each call.
      </Empty>
      {droppedNote}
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
      {droppedNote}
      {items.map((p, idx) => (
        <PinBoundary key={keyOf(p)} onRemove={() => unpin(keyOf(p))}>
          <SheetItem p={p} idx={idx} self={self} analysis={analysis} failed={failedScopes.includes(scopeKey(p))} onRemove={() => unpin(keyOf(p))} />
        </PinBoundary>
      ))}
      <footer className="ledger muted" style={{ fontSize: 11, marginTop: 14 }}>
        Source: {source === 'own' ? 'GRID VALORANT series files supplied by your team' : 'official GRID VALORANT data (Cloud9 × JetBrains hackathon release)'}{analysis.builtAt ? ` · data built ${analysis.builtAt.slice(0, 10)}` : ''}{analysis.version !== null ? ` · analysis version ${analysis.version}` : ''} · Patterns are associations in past games, not predictions.
      </footer>
    </article>
  )
}
