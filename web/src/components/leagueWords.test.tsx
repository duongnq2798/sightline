// Setup labels and lifts in plain, true words (SELF_REVIEW issue 47): no visible text calls a league share rare or
// "only", a lift under 2 never prints as "2.0×", and the match sheet's league line carries its counts and the label.
// Synthetic numbers only; static HTML, no browser and no API.
import type { ReactElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { AreaRate, Finding, Rate } from '../api'
import { liftText } from '../format'
import { togglePin, type Analysis, type PinScope } from '../pins'
import { finding } from '../testkit'
import { MatchSheet } from '../views/MatchSheet'
import { FindingCard } from './FindingViews'
import { leagueCounts, Lift } from './bits'

const rate = (k: number, n: number): Rate => ({ k, n, p: k / n, lo: Math.max(0, k / n - 0.05), hi: Math.min(1, k / n + 0.05), confidence: 'high' })
const html = (el: ReactElement) => renderToStaticMarkup(el).replace(/<!-- -->/g, '')
// Sentinels-like: 114/118 against 1635/3619 within 2.6 m and 1767/3619 within 8 m (lifts 2.15 and 1.979).
const team = rate(114, 118), base = rate(1635, 3619)
const area: AreaRate = { ...rate(1767, 3619), radius: 800 }
const NO_RARE = /\brare\b|\brarely\b|\bonly\b/i
const visible = (h: string) => h.replace(/<[^>]*>/g, ' ') + ' ' + [...h.matchAll(/(?:title|aria-label)="([^"]*)"/g)].map((m) => m[1]).join(' ')

describe('lift text (issue 47)', () => {
  it('prints two decimals, rounded down, for a value under 2 that would read as 2.0; one decimal otherwise', () => {
    expect(liftText(1.979)).toBe('1.97')
    expect(liftText(1.953)).toBe('1.95')
    expect(liftText(1.999999)).toBe('1.99')
    expect(liftText(1.94)).toBe('1.9')
    expect(liftText(2.0)).toBe('2.0')
    expect(liftText(3.386)).toBe('3.4')
  })

  it('the spot-only chip prints 1.97× for an area lift of 1.979, and calls nothing rare', () => {
    const out = html(<Lift lift={team.p / base.p} baseline={base} area={area} areaLift={team.p / area.p} radius={260} />)
    expect(out).toContain('Spot, not area · 1.97× league within 8 m')
    expect(out).not.toContain('2.0×')
    expect(out).toContain('title="At least twice as often as other teams within 2.6 m of this spot, but under twice as often within 8 m: other teams 49% (1767/3619) there"')
    expect(visible(out)).not.toMatch(NO_RARE)
  })

  it('a plain chip prints 1.95× for a lift of 1.953', () => {
    const b = rate(100, 1000)
    const out = html(<Lift lift={1.953} baseline={b} />)
    expect(out).toContain('1.95× league')
    expect(out).not.toContain('2.0×')
  })

  it('no chip, in any label, calls a share rare or only', () => {
    const b = rate(300, 1000)
    const cases = [
      <Lift lift={15.4} baseline={b} area={{ ...rate(400, 1000), radius: 800 }} areaLift={3.4} radius={320} />,
      <Lift lift={2.5} baseline={b} area={{ ...rate(600, 1000), radius: 800 }} areaLift={1.2} radius={320} />,
      <Lift lift={1.1} baseline={b} />, <Lift lift={1.6} baseline={b} />, <Lift lift={4} baseline={b} />,
    ]
    for (const c of cases) expect(visible(html(c))).not.toMatch(NO_RARE)
  })
})

describe('the match sheet league line (issue 47)', () => {
  const NOW: Analysis = { version: 40, builtAt: '2026-12-14T00:00:00Z' }
  const S: PinScope = { team: 'T1', map: 'mapone', selfScout: false, lastN: null }
  const setup: Finding = finding('setup:x', {
    kind: 'utility_setup', class: 'smoke', side: 'attacker', title: 'Toxic Screen at Mid Vent', rate: team, baseline: base,
    lift: team.p / base.p, area_baseline: area, area_lift: team.p / area.p, rate_label: 'attack rounds on Viper with this setup',
    layer: { type: 'setup', setup: { id: 'x', x: 0, y: 0, radius: 260, aim: { x: 1, y: 0, consistency: 0.9 }, ability: 'toxic-screen',
      ability_name: 'Toxic Screen', class: 'smoke', points: [], side: 'attacker', position_is_device: false } },
  })
  const sheet = html(<MatchSheet items={togglePin([], S, 'Team One', setup, NOW, '2026-12-14T10:00:00Z')} unpin={() => {}} clear={() => {}} analysis={NOW} source="starter" />)

  it('prints every league share with its count and radius', () => {
    expect(sheet).toContain('<span class="sheet-league">league 45% (1635/3619) within 2.6 m, 49% (1767/3619) within 8 m</span>')
    expect(leagueCounts(rate(200, 1000))).toBe('league 20% (200/1000)')
  })

  it('shows the setup label, with the lift under the bar in two decimals', () => {
    expect(sheet).toContain('Spot, not area · 1.97× league within 8 m')
    expect(sheet).not.toContain('2.0×')
  })

  it('the card prints the same label', () => {
    const card = html(<FindingCard f={setup} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />)
    expect(card).toContain('Spot, not area · 1.97× league within 8 m')
  })
})
