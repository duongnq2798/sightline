import type { Rate, SelfScoutKind, Side } from './api'

/** Whole percent; a non-zero rate under 1% keeps one decimal so it never reads as 0%, and a rate short of 1 that
 *  would round to 100% keeps one decimal, rounded down, so it never reads as 100% (199/200 is "99.5%"). Beyond one
 *  decimal: "<0.1%" and ">99.9%". findings._pct in Python follows the same rule with the same arithmetic. */
export function pct(p: number | null | undefined): string {
  if (p === null || p === undefined) return '–'
  if (p > 0 && p < 0.001) return '<0.1%'
  if (p > 0 && p < 0.0095) return `${(Math.floor(p * 1000 + 0.5) / 10).toFixed(1)}%`
  if (p < 1 && p > 0.999) return '>99.9%'
  if (p < 1 && p >= 0.995) return `${(Math.floor(p * 1000 + 1e-9) / 10).toFixed(1)}%`
  return `${Math.round(p * 100)}%`
}
export const sideShort = (s: Side | null | undefined) => (s === 'attacker' ? 'ATK' : s === 'defender' ? 'DEF' : '–')
export const sideLabel = (s: Side | null | undefined) => (s === 'attacker' ? 'Attack' : s === 'defender' ? 'Defense' : 'Both sides')
export const title = (s: string | null | undefined) => (s ? s.replace(/(^|[\s-/])\w/g, (m) => m.toUpperCase()) : '–')

export function clock(t: number | null | undefined): string {
  if (t === null || t === undefined) return '–'
  if (t < 0) return `buy −${Math.abs(Math.round(t))}s`
  const s = Math.round(t)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

/** "12 rounds", or "showing 40 of 79 rounds" when the list was capped. */
export const roundsShown = (shown: number, total?: number | null, noun = 'rounds') =>
  total !== undefined && total !== null && total > shown ? `showing ${shown} of ${total} ${noun}` : `${shown} ${noun}`

/** Forwardness on its stated scale: 0 = the team's own spawn, 1 = the enemy spawn (round-start positions). */
export function spawnAxis(v: number | null | undefined): string {
  if (v === null || v === undefined) return '–'
  if (v < 0) return 'behind their own spawn'
  if (v > 1) return 'past the enemy spawn'
  return `${Math.round(v * 100)}% of the way from their spawn to the enemy spawn`
}

/** A lift to one decimal (halves up), except that a value under the 2× bar that would print as "2.0" prints two
 *  decimals rounded down, so it never reads as reaching the bar: 1.979 is "1.97", 1.953 "1.95", 3.386 "3.4"
 *  (SELF_REVIEW issue 47; findings.lift_text in Python, same rule). */
export function liftText(x: number): string {
  const one = Math.floor(x * 10 + 0.5) / 10
  return x < 2 && one >= 2 ? (Math.floor(x * 100) / 100).toFixed(2) : one.toFixed(1)
}
/** A share with its count: "45% (1635/3619)". */
export const share = (r: Rate) => `${pct(r.p)} (${r.k}/${r.n})`
/** The lead-in for a self-scout note, true for what the note says (SELF_REVIEW issue 48): "Vary it" only when the
 *  note names other teams' counted spot to switch to. A pin stored before the kind existed gets the neutral word. */
export function selfScoutLead(kind: SelfScoutKind | null | undefined): string {
  if (kind === 'tell_alternative') return 'Vary it'
  if (kind === 'tell') return 'A tell'
  if (kind === 'map_standard') return 'Little to read'
  return 'Self-scout'
}
/** Who a view's text is about (SELF_REVIEW issue 55): the scouted team ("they") or, in self-scout, the reader's
 *  own team ("you"), so headers and sentences address the team the way the findings do. */
export function person(selfScout: boolean) {
  return selfScout
    ? { they: 'you', their: 'your', They: 'You', Their: 'Your', Them: 'You' }
    : { they: 'they', their: 'their', They: 'They', Their: 'Their', Them: 'Them' }
}
export const ci = (r: Rate) => `${pct(r.lo)}–${pct(r.hi)}`
export const frac = (r: Rate) => `${r.k}/${r.n}`
/** A team rate in running text: "64% (16/25, 95% CI 24%–91%)". */
export const rateText = (r: Rate) => `${pct(r.p)} (${frac(r)}, 95% CI ${ci(r)})`
export const metres = (cm: number | null | undefined) => (cm === null || cm === undefined ? '–' : `${Math.round(cm / 100)} m`)
/** A radius to one decimal, as the analysis prints it: "3.2 m", "8 m". */
export const metres1 = (cm: number) => `${Math.round(cm / 10) / 10} m`

/** How often the habit happens, at worst: from the low end of the Wilson 95% interval (stats.confidence_label).
 *  The API keys (high/medium/low/insufficient) stay; only the words a reader sees say what they measure. */
export const CONF_LABEL: Record<string, string> = {
  high: 'Most rounds', medium: 'Often', low: 'Sometimes', insufficient: 'Too few rounds',
}

export const CONF_HINT: Record<string, string> = {
  high: 'In at least half of the rounds, even at the low end of the 95% interval',
  medium: 'In at least a quarter of the rounds, even at the low end of the 95% interval',
  low: 'The low end of the 95% interval is under a quarter of the rounds',
  insufficient: 'Fewer than 6 rounds: shown, never ranked',
}

/** A time range in the round: "buy −15s to −6s", "0:04 to 0:12", or "buy −3s to 0:05". */
export function clockRange(a: number | null | undefined, b: number | null | undefined): string {
  if (a === null || a === undefined || b === null || b === undefined) return '–'
  if (a < 0 && b < 0) return `buy −${Math.abs(Math.round(a))}s to −${Math.abs(Math.round(b))}s`
  return `${clock(a)} to ${clock(b)}`
}
