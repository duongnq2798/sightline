import type { ReactNode } from 'react'
import type { Confidence, Rate, Side } from '../api'
import { CONF_HINT, CONF_LABEL, ci, frac, pct, sideShort } from '../format'

export const sideColor = (s: Side | null | undefined) => (s === 'attacker' ? 'var(--atk)' : 'var(--def)')

export function SideTag({ side }: { side: Side }) {
  return <span className={`side-tag ${side}`}>{sideShort(side)}</span>
}

/** How often, at worst (low end of the 95% interval), as shape + label, never colour alone:
 *  ● most rounds, ◐ often, ○ sometimes, ◌ too few rounds. */
export function ConfGlyph({ c, withLabel = true }: { c: Confidence; withLabel?: boolean }) {
  const r = 5
  return (
    <span className="conf" title={CONF_HINT[c]}>
      <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
        {c === 'high' && <circle cx="6" cy="6" r={r} fill="var(--ink)" />}
        {c === 'medium' && (<><circle cx="6" cy="6" r={r} fill="none" stroke="var(--ink)" strokeWidth="1.4" /><path d="M6 1 A5 5 0 0 1 6 11 Z" fill="var(--ink)" /></>)}
        {c === 'low' && <circle cx="6" cy="6" r={r} fill="none" stroke="var(--ink)" strokeWidth="1.4" />}
        {c === 'insufficient' && <circle cx="6" cy="6" r={r} fill="none" stroke="var(--muted)" strokeWidth="1.4" strokeDasharray="2 2" />}
      </svg>
      {withLabel && CONF_LABEL[c]}
    </span>
  )
}

/** A rate with its Wilson 95% interval and, optionally, the league baseline as a grey tick. */
/** counts: what k and n count (default "rounds"), printed after the fraction. */
export function RateBar({ r, baseline, label, counts = 'rounds' }: { r: Rate; baseline?: Rate | null; label?: string; counts?: string }) {
  return (
    <div className="rate" aria-label={`${label ?? 'Rate'} ${pct(r.p)}, ${frac(r)} ${counts}, 95% interval ${ci(r)}`}>
      <span className="big ledger">{pct(r.p)}</span>
      <div className="bar" aria-hidden="true">
        <div className="ci" style={{ left: `${r.lo * 100}%`, width: `${(r.hi - r.lo) * 100}%` }} />
        {baseline && baseline.n > 0 && <div className="base" style={{ left: `${baseline.p * 100}%` }} title={`League ${pct(baseline.p)}`} />}
        <div className="pt" style={{ left: `${r.p * 100}%` }} />
      </div>
      <span className="sub">
        {frac(r)} {counts} · 95% CI {ci(r)}{baseline && baseline.n > 0 ? ` · league ${pct(baseline.p)}` : ''}
      </span>
    </div>
  )
}

export function Lift({ lift, baseline }: { lift?: number | null; baseline?: Rate | null }) {
  if (!baseline || baseline.n < 20 || lift === null || lift === undefined) return null
  if (lift >= 2) return <span className="lift specific" title="Much more often than other teams in comparable rounds">Team-specific · {lift.toFixed(1)}× league</span>
  if (lift < 1.25) return <span className="lift" title="Other teams do this about as often">Map-standard</span>
  return <span className="lift">{lift.toFixed(1)}× league</span>
}

export function Skeleton({ h = 80, style }: { h?: number; style?: React.CSSProperties }) {
  return <div className="skeleton" aria-hidden="true" style={{ height: h, ...style }} />
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="empty">
      <h3>{title}</h3>
      <div>{children}</div>
    </div>
  )
}

export function ErrorBox({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const msg = error instanceof Error ? error.message : String(error)
  const notBuilt = /not built|store/i.test(msg)
  return (
    <div className="error-box" role="alert">
      <h3>{notBuilt ? 'The analysis store is not built' : 'Could not load this view'}</h3>
      <p className="ledger" style={{ margin: '0 0 10px', fontSize: 12 }}>{msg}</p>
      {notBuilt && <p style={{ margin: '0 0 10px' }}>Run <code className="ledger">python -m sightline build</code> once, then reload.</p>}
      {onRetry && <button className="btn" onClick={onRetry}>Retry</button>}
    </div>
  )
}

export function PinIcon({ filled }: { filled: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill={filled ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.6" aria-hidden="true">
      <path d="M12 17v5M9 3h6l-1 6 4 4H6l4-4-1-6z" strokeLinejoin="round" />
    </svg>
  )
}

export function Wordmark() {
  return (
    <svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true">
      {/* A cast spot and its aim ray: the same mark the map draws for every repeated setup. */}
      <rect x="0.5" y="0.5" width="33" height="33" rx="8" fill="var(--surface-2)" stroke="var(--line)" />
      <circle cx="10" cy="24" r="6.5" fill="none" stroke="var(--line-strong)" strokeWidth="1" strokeDasharray="2 2.4" />
      <circle cx="10" cy="24" r="2.6" fill="var(--ink)" />
      <line x1="10" y1="24" x2="26" y2="8" stroke="var(--accent)" strokeWidth="2.4" strokeLinecap="round" />
      <circle cx="26" cy="8" r="2" fill="var(--accent)" />
    </svg>
  )
}
