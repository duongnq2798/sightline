// One setup card, one league per circle (SELF_REVIEW issue 44): the multiple on the lift chip must be the card's rate
// over a league rate the card itself prints, for the circle the chip names. Synthetic numbers only; rendered to
// static HTML, no browser and no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { AreaRate, Finding, Rate } from '../api'
import { FindingCard } from './FindingViews'

const rate = (k: number, n: number): Rate => ({ k, n, p: k / n, lo: Math.max(0, k / n - 0.1), hi: Math.min(1, k / n + 0.1), confidence: 'medium' })
const area = (k: number, n: number, radius = 800): AreaRate => ({ ...rate(k, n), radius })

/** A setup finding with the given rate, own-circle league and area league (lifts computed as the API does). */
function setupFinding(r: Rate, base: Rate, radius: number, ar: AreaRate | null, title = 'Test Smoke at Somewhere'): Finding {
  return {
    id: 'setup:x', kind: 'utility_setup', class: 'smoke', side: 'attacker', title, statement: 'A made-up statement.',
    context: null, counter: null, self_scout_note: null, rate: r, baseline: base,
    lift: base.p > 0 ? r.p / base.p : null, area_baseline: ar, area_lift: ar && ar.p > 0 ? r.p / ar.p : null,
    score: 0.5, rate_label: 'attack rounds on testagent with this setup', games: null, evidence: [], evidence_total: 0,
    player: null,
    layer: { type: 'setup', setup: { id: 'x', x: 0, y: 0, radius, aim: { x: 1, y: 0, consistency: 0.9 }, ability: 'test-smoke',
      ability_name: 'Test Smoke', class: 'smoke', points: [], side: 'attacker', position_is_device: false } },
  } as Finding
}

const card = (f: Finding) =>
  renderToStaticMarkup(<FindingCard f={f} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />).replace(/<!-- -->/g, '')
const span = (html: string, cls: RegExp) => html.match(new RegExp(`class="${cls.source}"[^>]*>(.*?)</span>`))?.[1] ?? ''
export const chipOf = (html: string) => span(html, /lift[^"]*/)
export const subOf = (html: string) => span(html, /sub/)
/** The league text a card prints beside its bar (its own span since the compact cards of issue 45). */
export const leagueOf = (html: string) => span(html, /lg/)

/** The printed league rates: [percent text, radius text or null] for each circle the card's league text names. */
export function printedLeagues(text: string): [string, string | null][] {
  const m = text.match(/^league (.*)$/)
  if (!m) return []
  return m[1].split(', ').map((part) => {
    const w = part.match(/^([<>]?[\d.]+)% within ([\d.]+ m)$/)
    return w ? [w[1], w[2]] : [part.replace(/%$/, ''), null]
  })
}

/** Lowest and highest value a printed number can stand for: "4" is 3.5–4.5, "0.6" is 0.55–0.65. */
function bounds(txt: string): [number, number] {
  const v = parseFloat(txt.replace(/[<>]/, ''))
  const h = txt.includes('.') ? 0.05 : 0.5
  return [Math.max(0, v - h), v + h]
}

/** Null when the card holds the rule; otherwise what is wrong with it. */
export function ruleBreak(html: string): string | null {
  const chip = chipOf(html)
  const m = chip.match(/([\d.]+)× league(?: within ([\d.]+ m))?/)
  if (!m) return null // no multiple on the chip (map-standard, or no chip)
  const leagues = printedLeagues(leagueOf(html))
  const named = m[2] ?? null
  const hit = leagues.find(([, r]) => r === named)
  if (!hit) return `chip "${chip}" names ${named ?? 'no circle'}, the bar prints ${JSON.stringify(leagues)}`
  if (named === null && leagues.length !== 1) return `chip names no circle but the bar prints ${leagues.length} leagues`
  const [rlo, rhi] = bounds(span(html, /big ledger/).replace('%', ''))
  const [llo, lhi] = bounds(hit[0])
  const [mlo, mhi] = bounds(m[1])
  const qlo = rlo / lhi, qhi = llo > 0 ? rhi / llo : Infinity
  return qhi >= mlo && qlo <= mhi ? null : `chip ${m[1]}× is not ${span(html, /big ledger/)} over ${hit[0]}% (${qlo.toFixed(2)}–${qhi.toFixed(2)})`
}

describe('a setup card names the circle of every league number (issue 44)', () => {
  it('Shear-like: the chip names 8 m, the bar prints both circles, and the numbers divide', () => {
    // 63% (50/79); 4.1% (148/3601) within 3.2 m; 18.7% (673/3601) within 8 m.
    const html = card(setupFinding(rate(50, 79), rate(148, 3601), 320, area(673, 3601)))
    expect(chipOf(html)).toBe('Team-specific · 3.4× league within 8 m')
    expect(leagueOf(html)).toBe('league 4% within 3.2 m, 19% within 8 m')
    expect(html).toContain('title="League 4% within 3.2 m"')
    expect(html).toContain('title="League 19% within 8 m"')
    expect(html).toMatch(/aria-label="[^"]*, league 4% within 3\.2 m, 19% within 8 m"/)
    expect(ruleBreak(html)).toBeNull()
  })

  it('area lift the smaller and under 1.25: map-standard, and the chip names 8 m (issue 56)', () => {
    // 82% (65/79); 47% within 3.2 m; 81% within 8 m.
    const html = card(setupFinding(rate(65, 79), rate(470, 1000), 320, area(810, 1000)))
    expect(chipOf(html)).toBe('Map-standard · 1.0× league within 8 m')
    expect(leagueOf(html)).toBe('league 47% within 3.2 m, 81% within 8 m')
    expect(ruleBreak(html)).toBeNull()
  })

  it('no other team in the own circle (null lift): the chip names 8 m and the bar prints 0% and 21%', () => {
    const html = card(setupFinding(rate(30, 54), rate(0, 447), 260, area(92, 447)))
    expect(chipOf(html)).toBe('Team-specific · 2.7× league within 8 m')
    expect(leagueOf(html)).toBe('league 0% within 2.6 m, 21% within 8 m')
    expect(ruleBreak(html)).toBeNull()
  })

  it('an own circle just under 8 m does not print as a second "8 m"', () => {
    const html = card(setupFinding(rate(33, 40), rate(100, 1000), 799, area(120, 1000)))
    expect(leagueOf(html)).toBe('league 10% within 7.9 m, 12% within 8 m')
    expect(ruleBreak(html)).toBeNull()
  })

  it('a card with one circle (own radius already 8 m or wider) reads as before', () => {
    const base = rate(100, 1000)
    const html = card(setupFinding(rate(40, 100), base, 1350, area(100, 1000, 1350)))
    expect(chipOf(html)).toBe('Team-specific · 4.0× league')
    expect(leagueOf(html)).toBe('league 10%')
    expect(html).not.toContain(' within ')
    expect(html).toContain('title="League 10%"')
    expect(ruleBreak(html)).toBeNull()
  })

  it('a non-setup finding with a league reads as before', () => {
    const f: Finding = {
      id: 'plants:A', kind: 'attack_site', class: 'plants', side: 'attacker', title: 'They plant A', statement: 'A made-up statement.',
      context: null, counter: null, self_scout_note: null, rate: rate(30, 50), baseline: rate(200, 1000), lift: 3,
      score: 0.5, layer: { type: 'plants', site: 'A' }, rate_label: 'attack plants on A', games: null, evidence: [],
      evidence_total: 0, player: null,
    } as Finding
    const html = card(f)
    expect(chipOf(html)).toBe('Team-specific · 3.0× league')
    expect(leagueOf(html)).toBe('league 20%')
    expect(html).not.toContain(' within ')
    expect(ruleBreak(html)).toBeNull()
  })

  it('holds the rule on every card of a small table of synthetic setups', () => {
    // [team k, team n, own-circle league k, own radius (cm), area league k (null: no area), area radius], league n 1000.
    // The area circle contains the own circle, so its league k is never smaller and the chip always names it.
    // 799 cm: an own circle that would round to the area's "8 m" prints "7.9 m".
    const table: [number, number, number, number, number | null, number][] = [
      [50, 79, 41, 320, 187, 800], [65, 79, 470, 320, 810, 800], [30, 54, 0, 260, 210, 800], [12, 12, 50, 260, 550, 800],
      [12, 12, 50, 260, 50, 800], [40, 100, 100, 1350, 100, 1350], [40, 100, 360, 300, 380, 800], [9, 20, 5, 260, 30, 800],
      [70, 90, 0, 410, 6, 800], [20, 80, 240, 500, null, 0], [33, 40, 100, 799, 120, 800], [5, 50, 1, 260, 3, 800],
    ]
    for (const [k, n, bk, radius, ak, ar] of table) {
      const html = card(setupFinding(rate(k, n), rate(bk, 1000), radius, ak === null ? null : area(ak, 1000, ar)))
      expect(ruleBreak(html), `${k}/${n}, league ${bk}/1000 @${radius}, area ${ak}/1000 @${ar}: ${chipOf(html)} | ${leagueOf(html)}`).toBeNull()
    }
  })
})
