// Compact finding cards (SELF_REVIEW issue 45): a card keeps every number the rules require, and the statement it
// no longer shows stays in the markup. Synthetic findings only; rendered to static HTML, no browser and no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { AreaRate, Finding, Rate, Setup } from '../api'
import { SetupRow } from '../views/Utility'
import { FindingCard } from './FindingViews'

const DASH = '–'
const rate = (k: number, n: number, lo: number, hi: number): Rate => ({ k, n, p: k / n, lo, hi, confidence: 'medium' })
const STATEMENT = 'TestPlayer (Testagent) uses Test Smoke from the same spot at Somewhere (14 m from B site) in 50/79 attack '
  + 'rounds on Testagent across 5 of those 6 games (63%), during the buy phase, with near-identical aim. Testagent was in 6 of their 7 games here.'
const base = rate(148, 3601, 0.035, 0.048)
const area: AreaRate = { ...rate(673, 3601, 0.17, 0.2), radius: 800 }
const f: Finding = {
  id: 'setup:x', kind: 'utility_setup', class: 'smoke', side: 'attacker', title: 'Test Smoke at Somewhere', statement: STATEMENT,
  context: null, counter: null, self_scout_note: null, rate: rate(50, 79, 0.49, 0.75), baseline: base, lift: (50 / 79) / base.p,
  area_baseline: area, area_lift: (50 / 79) / area.p, score: 0.5, rate_label: 'attack rounds on Testagent with this setup',
  rate_label_short: 'rounds on Testagent', games: null, evidence: [], evidence_total: 0, player: null,
  layer: { type: 'setup', setup: { id: 'x', x: 0, y: 0, radius: 320, aim: { x: 1, y: 0, consistency: 0.9 }, ability: 'test-smoke',
    ability_name: 'Test Smoke', class: 'smoke', points: [], side: 'attacker', position_is_device: false } },
} as Finding

const strip = (html: string) => html.replace(/<!-- -->/g, '')
const inner = (html: string, cls: string, tag = 'span') => html.match(new RegExp(`<${tag} class="${cls}"[^>]*>(.*?)</${tag}>`))?.[1] ?? null

describe('a compact finding card (issue 45)', () => {
  const html = strip(renderToStaticMarkup(<FindingCard f={f} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />))

  it('keeps the side, kind, confidence, title, big rate, k/n with its count, the 95% CI, the league and the chip', () => {
    expect(html).toContain('class="side-tag attacker"')
    expect(html).toContain('Utility · smoke')
    expect(html).toMatch(/<span class="kicker">.*<span class="conf"[^>]*>.*Often<\/span><\/span>/)
    expect(html).toMatch(/<span class="title-row"><h3>Test Smoke at Somewhere<\/h3><span class="big ledger">63%<\/span><\/span>/)
    expect(inner(html, 'sub')).toBe(`50/79 rounds on Testagent · 95% CI 49%${DASH}75%`) // the short label (issue 46)
    expect(inner(html, 'lg')).toBe('league 4% within 3.2 m, 19% within 8 m')
    expect(html).toContain('Team-specific · 3.4× league within 8 m')
    expect(html).toContain('aria-label="Pin “Test Smoke at Somewhere” to the match sheet"')
  })

  it('keeps the full statement in the markup, in the element the card hides visually', () => {
    expect(inner(html, 'stmt', 'p')).toBe(STATEMENT)
    expect(STATEMENT.length).toBeGreaterThan(200)
  })

  it('applies the classes its layout depends on', () => {
    expect(html).toContain('class="rate compact"')
    expect(html).toContain('<p class="stmt">')
    expect(html).toContain('class="title-row"')
    expect(html).toContain('<span class="foot-row">')
  })

  it('keeps the rate bar aria-label with every number', () => {
    expect(html).toContain(`aria-label="Test Smoke at Somewhere 63%, 50/79 attack rounds on Testagent with this setup, 95% interval 49%${DASH}75%, league 4% within 3.2 m, 19% within 8 m"`)
  })

  it('a finding without a league prints no league line and no empty chip row', () => {
    const op = strip(renderToStaticMarkup(<FindingCard f={{ ...f, kind: 'operator_usage', class: 'operator', baseline: null, lift: null,
      area_baseline: null, area_lift: null, layer: { type: 'operator', side: 'attacker' } }} active={false} pinned onSelect={() => {}} onPin={() => {}} />))
    expect(inner(op, 'lg')).toBeNull()
    expect(op).toContain('<span class="foot-row"></span>') // hidden by .foot-row:empty
    expect(op).toContain('aria-label="Remove “Test Smoke at Somewhere” from the match sheet"')
  })
})

describe('the Utility setup list uses the same compact card (issue 45)', () => {
  const s = {
    id: 'x', ability: 'test-smoke', ability_name: 'Test Smoke', class: 'smoke', position_is_device: false, agent: 'testagent',
    side: 'attacker', x: 0, y: 0, radius: 320, casts: 50, rate_side: rate(50, 100, 0.4, 0.6), rate_agent: f.rate, games_with: 5,
    games_total: 6, timing: { median: -10, p25: null, p75: null, buy_phase_share: null }, aim: { x: 1, y: 0, consistency: 0.9 },
    players: [{ name: 'TestPlayer', casts: 50 }], near_site: null, site_distance_cm: null, place: 'at Somewhere', place_detail: 'at Somewhere',
    outcome: { diff: null, lo: null, hi: null, n_with: 0, n_without: 0, reportable: false }, points: [], evidence: [], evidence_total: 0,
    baseline: base, lift: f.lift, area_baseline: area, area_lift: f.area_lift, rate_label_short: 'rounds on Testagent',
  } as Setup
  const html = strip(renderToStaticMarkup(<SetupRow s={s} active={false} onClick={() => {}} />))

  it('prints the title with the big rate, k/n with the CI, the league beside the bar and the chip', () => {
    expect(html).toMatch(/<span class="title-row"><h3>Test Smoke · at Somewhere<\/h3><span class="big ledger">63%<\/span><\/span>/)
    expect(html).toContain('class="rate compact"')
    expect(inner(html, 'sub')).toBe(`50/79 rounds on Testagent · 95% CI 49%${DASH}75%`) // as the finding card prints it
    expect(html).toContain(`aria-label="Test Smoke 63%, 50/79 rounds on Testagent, 95% interval`)
    expect(inner(html, 'lg')).toBe('league 4% within 3.2 m, 19% within 8 m')
    expect(html).toContain('Team-specific · 3.4× league within 8 m')
    expect(html).toMatch(/<span class="kicker">.*<span class="conf"/)
  })
})

// The longest short label of each kind, as findings.SHORT_LABEL produces it (tests/test_card_label.py checks the same
// rule over every label the catalog allows); the frontend prints whichever label the API sends.
const LONGEST: Record<Finding['kind'], string> = {
  utility_setup: 'rounds on Brimstone', operator_usage: 'rounds with an Operator bought',
  operator_position: 'Operator rounds here before 0:20', operator_forwardness: 'Operator rounds further forward',
  attack_site: 'full-buy plants', opening_duel: 'rounds with opening duel here',
}

describe('the card prints the short count label on one line (issue 46)', () => {
  it('prints the short label on the card while the aria-label keeps the full one', () => {
    const op = { ...f, kind: 'operator_usage', class: 'operator', title: 'Operator on defense', side: 'defender', baseline: null,
      lift: null, area_baseline: null, area_lift: null, layer: { type: 'operator', side: 'defender' },
      rate: rate(26, 81, 0.23, 0.43), rate_label: 'defense rounds with an Operator bought', rate_label_short: 'rounds with an Operator bought' } as Finding
    const h = strip(renderToStaticMarkup(<FindingCard f={op} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />))
    expect(inner(h, 'sub')).toBe(`26/81 rounds with an Operator bought · 95% CI 23%${DASH}43%`)
    expect(h).toContain(`aria-label="Operator on defense 32%, 26/81 defense rounds with an Operator bought, 95% interval 23%${DASH}43%"`)
    expect(h).toMatch(/<h3>Operator on defense<\/h3><span class="big ledger">32%<\/span>/)
    expect(h.match(/32%/g)).toHaveLength(2) // the big rate and the aria-label: the title no longer repeats it
  })

  it('fits k/n, the label and the interval in 62 characters for every kind, worst case 999/999 and decimals at both ends', () => {
    // lo 99.6% keeps one decimal, hi >99.9%: the widest interval the formatter prints.
    const worst: Rate = { k: 999, n: 999, p: 0.9985, lo: 0.9962, hi: 0.9995, confidence: 'high' }
    for (const [kind, label] of Object.entries(LONGEST)) {
      const h = strip(renderToStaticMarkup(<FindingCard f={{ ...f, kind: kind as Finding['kind'], rate: worst, rate_label_short: label }}
        active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />))
      const line = (inner(h, 'sub') ?? '').replace(/&gt;/g, '>')
      expect(line).toBe(`999/999 ${label} · 95% CI 99.6%${DASH}>99.9%`)
      expect(line.length, `${kind}: ${line}`).toBeLessThanOrEqual(62)
    }
  })

  it('a finding pinned before the short label existed falls back to the full label', () => {
    const old = { ...f, rate_label_short: undefined }
    const h = strip(renderToStaticMarkup(<FindingCard f={old} active={false} pinned={false} onSelect={() => {}} onPin={() => {}} />))
    expect(inner(h, 'sub')).toBe(`50/79 attack rounds on Testagent with this setup · 95% CI 49%${DASH}75%`)
  })
})
