// The rate bar prints issue 29's counts label (SELF_REVIEW issue 31). Rendered to static HTML: no browser, no API.
import { renderToStaticMarkup } from 'react-dom/server'
import type { ReactElement } from 'react'
import { describe, expect, it } from 'vitest'
import type { Finding, Rate } from '../api'
import { LeagueRows, Lift, RateBar, smallerLift } from './bits'
import { EvidencePanel, FindingCard, PerGameRow } from './FindingViews'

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

describe('PerGameRow (issue 36)', () => {
  const games = [
    { game_id: 'g4', date: '2025-08-29', opponent: 'Team D', k: 10, n: 11 },
    { game_id: 'g3', date: '2025-08-15', opponent: 'Team C', k: 11, n: 12 },
    { game_id: 'g2', date: '2025-08-02', opponent: null, k: 9, n: 13 },
    { game_id: 'g1', date: null, opponent: 'Team A', k: 0, n: 5 },
  ]

  it("prints each game's fraction in the order given (newest first)", () => {
    const html = renderToStaticMarkup(<PerGameRow games={games} />)
    const cells = [...html.matchAll(/<li[^>]*>(.*?)<\/li>/g)].map((m) => m[1].replace(/<!-- -->/g, ''))
    expect(cells).toEqual(['10/11', '11/12', '9/13', '0/5'])
  })

  it('names each game for screen readers and marks a game without the habit', () => {
    const html = renderToStaticMarkup(<PerGameRow games={games} />)
    expect(html).toContain('aria-label="2025-08-29 vs Team D: 10 of 11 rounds"')
    expect(html).toContain('aria-label="2025-08-02: 9 of 13 rounds"')
    expect(html).toContain('class="none" title="undated vs Team A: 0 of 5 rounds"')
  })
})

describe('EvidencePanel interval note (issue 41)', () => {
  const f: Finding = {
    id: 'op:defender:usage', kind: 'operator_usage', class: 'operator', side: 'defender',
    title: 'Operator on defense', statement: 'A made-up statement.', context: null, counter: null,
    self_scout_note: null, rate: { ...r, deff: 1.8, n_eff: 16 / 1.8 }, baseline: null, lift: null, score: 0.5,
    layer: { type: 'operator', side: 'defender' }, rate_label: 'defense rounds with an Operator bought',
    games: { k: 5, n: 6 }, evidence: [], evidence_total: 0, player: null,
  }
  const NOTE = 'the interval allows for rounds of the same game being alike'

  it('says once, on the rate, that the 95% CI allows for rounds of one game', () => {
    const html = renderToStaticMarkup(<EvidencePanel f={f} onRound={() => {}} selfScout={false} />).replace(/<!-- -->/g, '')
    expect(html).toContain(`88% (95% CI 64%${DASH}97%)<span class="muted"> · ${NOTE}</span>`)
    expect(html.split(NOTE).length - 1).toBe(1)
  })

  it('says nothing for a rate whose interval does not', () => {
    const html = renderToStaticMarkup(<EvidencePanel f={{ ...f, rate: r }} onRound={() => {}} selfScout={false} />)
    expect(html).not.toContain(NOTE)
  })
})

describe('Lift and league rows: the two-circle rule (issue 43)', () => {
  const base: Rate = { k: 148, n: 3601, p: 148 / 3601, lo: 0.035, hi: 0.048, confidence: 'low' }
  const area = { k: 673, n: 3601, p: 673 / 3601, lo: 0.17, hi: 0.2, confidence: 'low' as const, radius: 800 }
  const html = (el: ReactElement) => renderToStaticMarkup(el).replace(/<!-- -->/g, '')

  it('takes the smaller lift, a null lift counting as larger than any number', () => {
    expect(smallerLift(15.4, 3.4)).toBe(3.4)
    expect(smallerLift(null, 3.4)).toBe(3.4)
    expect(smallerLift(2.5, null)).toBe(2.5)
    expect(smallerLift(null, undefined)).toBeNull()
  })

  it('calls a setup team-specific only when both lifts are 2 or more, with the smaller one', () => {
    expect(html(<Lift lift={15.4} baseline={base} area={area} areaLift={3.4} />)).toContain('Team-specific · 3.4× league')
  })

  it('calls a spot that is twice the league only at its exact position "Spot, not area", not team-specific', () => {
    const out = html(<Lift lift={15.4} baseline={base} area={area} areaLift={1.4} />)
    expect(out).not.toContain('Team-specific')
    expect(out).toContain('Spot, not area · 1.4× league within 8 m')
  })

  it('keeps map-standard and the single-lift labels for findings without an area circle', () => {
    expect(html(<Lift lift={1.1} baseline={base} area={area} areaLift={0.9} />)).toContain('Map-standard')
    expect(html(<Lift lift={2.5} baseline={base} />)).toContain('Team-specific · 2.5× league')
    expect(html(<Lift lift={2.5} baseline={{ ...base, n: 10 }} />)).toBe('')
  })

  it('prints both league rows with their radii', () => {
    const out = html(<dl><LeagueRows baseline={base} radius={320} area={area} /></dl>)
    expect(out).toContain('<dt>League</dt><dd>4% (148/3601) within 3.2 m of this spot</dd>')
    expect(out).toContain('<dt>League, area</dt><dd>19% (673/3601) within 8 m</dd>')
    expect(html(<dl><LeagueRows baseline={base} radius={1350} area={{ ...area, radius: 1350 }} /></dl>)).not.toContain('area')
  })
})
