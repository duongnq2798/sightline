// The rate bar prints issue 29's counts label (SELF_REVIEW issue 31). Rendered to static HTML: no browser, no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { Finding, Rate } from '../api'
import { RateBar } from './bits'
import { FindingCard } from './FindingViews'

const DASH = '–'
const r: Rate = { k: 14, n: 16, p: 14 / 16, lo: 0.64, hi: 0.97, confidence: 'high' }
const league: Rate = { k: 30, n: 120, p: 0.25, lo: 0.18, hi: 0.33, confidence: 'medium' }

/** Text of the first element with this class, without the comment markers React puts between text nodes. */
function textOf(html: string, cls: string): string {
  const m = html.match(new RegExp(`class="${cls}"[^>]*>(.*?)</span>`))
  return (m ? m[1] : '').replace(/<!-- -->/g, '')
}
const ariaLabel = (html: string) => html.match(/aria-label="([^"]*)"/)?.[1] ?? ''

describe('RateBar', () => {
  it('prints the fraction, its counts label and the 95% CI', () => {
    const html = renderToStaticMarkup(<RateBar r={r} counts="defense rounds with an Operator bought" />)
    expect(textOf(html, 'big ledger')).toBe('88%')
    expect(textOf(html, 'sub')).toBe(`14/16 defense rounds with an Operator bought · 95% CI 64%${DASH}97%`)
    expect(ariaLabel(html)).toBe(`Rate 88%, 14/16 defense rounds with an Operator bought, 95% interval 64%${DASH}97%`)
  })

  it('says "rounds" when no label is given', () => {
    expect(textOf(renderToStaticMarkup(<RateBar r={r} />), 'sub')).toBe(`14/16 rounds · 95% CI 64%${DASH}97%`)
  })

  it('adds the league share and its tick only when there is a baseline', () => {
    const none = renderToStaticMarkup(<RateBar r={r} counts="x" />)
    expect(textOf(none, 'sub')).not.toContain('league')
    expect(none).not.toContain('class="base"')
    const empty = renderToStaticMarkup(<RateBar r={r} counts="x" baseline={{ ...league, k: 0, n: 0 }} />)
    expect(textOf(empty, 'sub')).not.toContain('league')
    const withBase = renderToStaticMarkup(<RateBar r={r} counts="x" baseline={league} />)
    expect(textOf(withBase, 'sub')).toBe(`14/16 x · 95% CI 64%${DASH}97% · league 25%`)
    expect(withBase).toContain('class="base"')
  })
})

describe('RateBar for a perfect rate (issue 32)', () => {
  // Intervals as stats.wilson now returns them: the upper bound is exactly 1 when k = n.
  it('prints 100% for 6/6 and the upper bound as 100%', () => {
    const six: Rate = { k: 6, n: 6, p: 1, lo: 0.6096657120978346, hi: 1.0, confidence: 'high' }
    const html = renderToStaticMarkup(<RateBar r={six} counts="rounds" />)
    expect(textOf(html, 'big ledger')).toBe('100%')
    expect(textOf(html, 'sub')).toBe(`6/6 rounds · 95% CI 61%${DASH}100%`)
  })
  it('prints 66/66, whose upper bound was 0.9999999999999999 before the fix, with an upper bound of 100%', () => {
    const all: Rate = { k: 66, n: 66, p: 1, lo: 0.9449974429864586, hi: 1.0, confidence: 'high' }
    expect(textOf(renderToStaticMarkup(<RateBar r={all} />), 'sub')).toBe(`66/66 rounds · 95% CI 94%${DASH}100%`)
  })
})

describe('FindingCard', () => {
  const f: Finding = {
    id: 'op-pos-defender', kind: 'operator_position', class: 'operator', side: 'defender',
    title: 'Their Operator plays further forward', statement: 'A made-up statement.', context: null, counter: null,
    self_scout_note: null, rate: r, baseline: null, lift: null, score: 0.5, layer: { type: 'operator', side: 'defender' },
    rate_label: 'defense Operator rounds further forward than the league median',
    games: { k: 5, n: 6 }, evidence: [], evidence_total: 0, player: null,
  }

  it("passes the finding's rate_label to the rate bar", () => {
    const html = renderToStaticMarkup(<FindingCard f={f} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />)
    expect(textOf(html, 'sub')).toBe(`14/16 defense Operator rounds further forward than the league median · 95% CI 64%${DASH}97%`)
    expect(html).toContain(`aria-label="Their Operator plays further forward 88%, 14/16 defense Operator rounds further forward than the league median, 95% interval 64%${DASH}97%"`)
  })
})
