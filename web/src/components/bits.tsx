import type { ReactNode } from 'react'
import type { AreaRate, Confidence, Finding, Rate, Side } from '../api'
import { CONF_HINT, CONF_LABEL, ci, frac, liftText, metres1, pct, share, sideShort } from '../format'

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

/** A setup's league circles: its own radius (cm) and the area baseline. Two circles only when the area circle is
 *  wider than the setup's own (SELF_REVIEW issue 43); otherwise the card reads as one circle, without radii. */
export interface Circles { radius: number; area?: AreaRate | null }

export function twoCircles(c?: Circles | null): c is Circles & { area: AreaRate } {
  return !!c && !!c.area && c.area.radius > c.radius
}

/** The own circle's radius as printed beside the area's: one decimal, rounded down when rounding would print the
 *  area's radius (a 7.99 m circle reads "7.9 m", not "8 m" twice). */
export function ownRadius(c: Circles & { area: AreaRate }): string {
  const t = metres1(c.radius)
  return t === metres1(c.area.radius) ? `${Math.floor(c.radius / 10) / 10} m` : t
}

/** The league text for a rate bar (SELF_REVIEW issue 44). With two circles it prints both league rates, each with its
 *  radius, so whichever circle the lift chip names, the card prints that circle's league rate and the two divide. */
export function leagueText(baseline?: Rate | null, circles?: Circles | null): string {
  if (!baseline || baseline.n === 0) return ''
  if (!twoCircles(circles)) return `league ${pct(baseline.p)}`
  return `league ${pct(baseline.p)} within ${ownRadius(circles)}, ${pct(circles.area.p)} within ${metres1(circles.area.radius)}`
}

/** The league line with counts, for the match sheet (issue 47): "league 45% (1635/3619) within 2.6 m, 49% (1767/3619)
 *  within 8 m", or "league 20% (200/1000)" with one circle. */
export function leagueCounts(baseline?: Rate | null, circles?: Circles | null): string {
  if (!baseline || baseline.n === 0) return ''
  if (!twoCircles(circles)) return `league ${share(baseline)}`
  return `league ${share(baseline)} within ${ownRadius(circles)}, ${share(circles.area)} within ${metres1(circles.area.radius)}`
}

/** A rate with its Wilson 95% interval and, optionally, the league baseline as a grey tick (one per circle).
 *  counts: what k and n count (default "rounds"), printed after the fraction.
 *  variant "card" (finding cards, issue 45): the card prints the big rate on its title line (CardRate), so here the
 *  bar shares a line with the league text its ticks mark, and one ledger line below holds k/n, what n counts and the
 *  95% CI. The aria-label is the same in both.
 *  short: the card's ledger line names what n counts with this shorter label (findings.SHORT_LABEL, issue 46), so
 *  k/n, the label and the interval fit on one line; the aria-label keeps the full ``counts``. */
export function RateBar({ r, baseline, label, counts = 'rounds', short, circles, variant }: {
  r: Rate; baseline?: Rate | null; label?: string; counts?: string; short?: string; circles?: Circles | null; variant?: 'card'
}) {
  const league = leagueText(baseline, circles)
  const two = twoCircles(circles)
  const card = variant === 'card'
  return (
    <div className={card ? 'rate compact' : 'rate'} aria-label={`${label ?? 'Rate'} ${pct(r.p)}, ${frac(r)} ${counts}, 95% interval ${ci(r)}${league ? `, ${league}` : ''}`}>
      {!card && <span className="big ledger">{pct(r.p)}</span>}
      <div className="bar" aria-hidden="true">
        <div className="ci" style={{ left: `${r.lo * 100}%`, width: `${(r.hi - r.lo) * 100}%` }} />
        {baseline && baseline.n > 0 && <div className="base" style={{ left: `${baseline.p * 100}%` }}
          title={two ? `League ${pct(baseline.p)} within ${ownRadius(circles)}` : `League ${pct(baseline.p)}`} />}
        {two && baseline && baseline.n > 0 && <div className="base area" style={{ left: `${circles.area.p * 100}%` }}
          title={`League ${pct(circles.area.p)} within ${metres1(circles.area.radius)}`} />}
        <div className="pt" style={{ left: `${r.p * 100}%` }} />
      </div>
      {card ? (
        <>
          {league && <span className="lg">{league}</span>}
          <span className="sub">{frac(r)} {short ?? counts} · 95% CI {ci(r)}</span>
        </>
      ) : (
        <span className="sub">
          {frac(r)} {counts} · 95% CI {ci(r)}{league ? ` · ${league}` : ''}
        </span>
      )}
    </div>
  )
}

/** A finding card's title line: the title, and the big rate right-aligned so rates line up down the list (issue 45). */
export function CardTitle({ title, r }: { title: string; r: Rate }) {
  return (
    <span className="title-row">
      <h3>{title}</h3>
      <span className="big ledger">{pct(r.p)}</span>
    </span>
  )
}

/** The smaller of a setup's two lifts (its own circle and the area circle), as findings.smaller_lift: a null lift
 *  (no other team's cast in that circle) counts as larger than any number. */
export function smallerLift(lift: number | null | undefined, areaLift: number | null | undefined): number | null {
  const a = lift ?? null, b = areaLift ?? null
  return a === null ? b : b === null ? a : Math.min(a, b)
}

/** The league label, decided as findings.setup_label: team-specific only when the lift is 2 or more in both the
 *  team's circle and the area circle (SELF_REVIEW issue 43); map-standard when the smaller lift is under 1.25, the
 *  one rule the label, the score and the self-scout kind also use (issue 56).
 *  With two circles every multiple names the circle it comes from (issue 44), and the rate bar prints that circle's
 *  league rate, so the chip's multiple is the card's rate over a league rate the card prints. */
export function Lift({ lift, baseline, area, areaLift, radius }: {
  lift?: number | null; baseline?: Rate | null; area?: AreaRate | null; areaLift?: number | null; radius?: number
}) {
  if (!baseline || baseline.n < 20) return null
  const eff = area ? smallerLift(lift, areaLift) : (lift ?? null)
  const c = { radius: radius ?? 0, area }
  const two = radius !== undefined && twoCircles(c)
  // The circle the smaller lift comes from: the area's when its lift is the smaller (or the own circle's is null).
  const fromArea = area && areaLift != null && eff === areaLift
  const within = two ? ` within ${fromArea ? metres1(area!.radius) : ownRadius(c as Circles & { area: AreaRate })}` : ''
  // Lifts print rounded down (liftText), so a value under 2 never reads as reaching the bar (issue 47).
  if (eff !== null && eff >= 2) return <span className="lift specific" title={`At least twice as often as other teams in comparable rounds${two ? ', at this spot and in the area around it' : ''}`}>Team-specific · {liftText(eff)}× league{within}</span>
  if (eff !== null && eff < 1.25) return <span className="lift" title={`Other teams do this about as often${within}`}>Map-standard · {liftText(eff)}× league{within}</span>
  if (lift != null && lift >= 2 && area && areaLift != null) {
    // "Spot, not area" (label key spot_only): twice the league at the exact spot, not in the area. Nothing here calls the
    // league share rare: at a 45% share the team is still at least twice as often at the spot.
    const own = two ? ` within ${ownRadius(c as Circles & { area: AreaRate })} of this spot` : ' at this spot'
    return <span className="lift" title={`At least twice as often as other teams${own}, but under twice as often within ${metres1(area.radius)}: other teams ${share(area)} there`}>Spot, not area · {liftText(areaLift)}× league within {metres1(area.radius)}</span>
  }
  if (eff === null) return null
  return <span className="lift">{liftText(eff)}× league{within}</span>
}

const points1 = (v: number) => { const n = Math.floor(v * 1000 + 0.5) / 10; return n > 0 ? `+${n.toFixed(1)}` : n < 0 ? `−${(-n).toFixed(1)}` : '0.0' }

/** Operator usage against the league (issue 50): worded by the interval of the difference, never by the lift alone,
 *  so a lift of 0.5 with an interval that includes zero reads "About as often as league". */
export function LeagueDirection({ d, lift }: { d: NonNullable<Finding['league_difference']>; lift?: number | null }) {
  const ci = `difference ${points1(d.diff)} points, 95% CI ${points1(d.lo)} to ${points1(d.hi)}`
  if (d.direction === 'same') return <span className="lift" title={`The interval of the difference includes zero (${ci})`}>About as often as league</span>
  const word = d.direction === 'more' ? 'More' : 'Less'
  return <span className={d.direction === 'more' ? 'lift specific' : 'lift'} title={`${word} often than other teams on this map and side (${ci})`}>{word} often than league{lift != null ? ` · ${liftText(lift)}×` : ''}</span>
}

/** The chip a finding card and the match sheet print: Operator usage by its difference interval, every other kind by
 *  its lift (with the setup's two circles). */
export function FindingChip({ f }: { f: Finding }) {
  if (f.league_difference) return <LeagueDirection d={f.league_difference} lift={f.lift} />
  if (f.kind === 'operator_usage') return null // an older pin, or too few rounds to compare
  const radius = f.layer.type === 'setup' ? f.layer.setup.radius : undefined
  return <Lift lift={f.lift} baseline={f.baseline} area={f.area_baseline} areaLift={f.area_lift} radius={radius} />
}

/** League rows for a setup: its own circle, and the area circle when that is wider. */
export function LeagueRows({ baseline, radius, area }: { baseline?: Rate | null; radius: number; area?: AreaRate | null }) {
  if (!baseline || baseline.n === 0) return null
  const c = { radius, area }
  const two = twoCircles(c)
  return (
    <>
      <dt>League</dt><dd>{pct(baseline.p)} ({baseline.k}/{baseline.n}){two ? ` within ${ownRadius(c as Circles & { area: AreaRate })} of this spot` : ''}</dd>
      {two && <><dt>League, area</dt><dd>{pct(area!.p)} ({area!.k}/{area!.n}) within {metres1(area!.radius)}</dd></>}
    </>
  )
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
