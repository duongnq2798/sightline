// Operator usage against the league (SELF_REVIEW issue 50): the card's chip is worded by the interval of the
// difference, never by the lift alone. Synthetic numbers; static HTML, no browser and no API.
import type { ReactElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { Finding, Rate } from '../api'
import { finding } from '../testkit'
import { FindingChip } from './bits'
import { EvidencePanel, FindingCard } from './FindingViews'

const html = (el: ReactElement) => renderToStaticMarkup(el).replace(/<!-- -->/g, '')
const rate = (k: number, n: number): Rate => ({ k, n, p: k / n, lo: k / n - 0.1, hi: k / n + 0.1, confidence: 'medium' })
const op = (k: number, lk: number, direction: 'more' | 'less' | 'same', lo: number, hi: number): Finding => finding('op:defender:usage', {
  title: 'Operator on defense', rate: rate(k, 80), baseline: rate(lk, 400), lift: (k / 80) / (lk / 400),
  rate_label: 'defense rounds with an Operator bought', rate_label_short: 'rounds with an Operator bought',
  league_difference: { diff: k / 80 - lk / 400, lo, hi, direction },
})

describe('Operator usage chip (issue 50)', () => {
  it('says more or less often only when the interval excludes zero, with the lift', () => {
    expect(html(<FindingChip f={op(48, 60, 'more', 0.3, 0.57)} />)).toContain('More often than league · 4.0×')
    expect(html(<FindingChip f={op(8, 240, 'less', -0.6, -0.4)} />)).toContain('Less often than league · 0.2×')
  })

  it('says about as often when the interval includes zero, even at a lift far from 1', () => {
    const out = html(<FindingChip f={op(12, 40, 'same', -0.02, 0.2)} />) // lift 1.5
    expect(out).toContain('About as often as league')
    expect(out).toContain('title="The interval of the difference includes zero (difference +5.0 points, 95% CI −2.0 to +20.0)"')
    expect(out).not.toMatch(/Team-specific|Map-standard|×/)
  })

  it('an older pin without the difference prints no chip rather than a lift label', () => {
    expect(html(<FindingChip f={finding('op:defender:usage', { baseline: rate(60, 400), lift: 3 })} />)).toBe('')
  })

  it('the card prints the league beside the bar, and the Evidence panel the league with its count and the difference', () => {
    const f = op(48, 60, 'more', 0.3, 0.57)
    const card = html(<FindingCard f={f} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />)
    expect(card).toContain('<span class="lg">league 15%</span>')
    expect(card).toContain('More often than league')
    const panel = html(<EvidencePanel f={f} onRound={() => {}} selfScout={false} />)
    expect(panel).toContain('<dt>League</dt><dd>15% (60/400)</dd>')
    expect(panel).toContain('<dt>Against league</dt><dd>+45.0 points (95% CI +30.0 to +57.0) · more often than other teams</dd>')
  })
})
