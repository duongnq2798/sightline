// One map-standard rule (SELF_REVIEW issue 56): the chip says map-standard exactly when findings.setup_label does,
// that is when the smaller of the two lifts is under 1.25, and it names the circle that lift comes from.
// Synthetic numbers only; static render, no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { AreaRate, Rate } from '../api'
import { Lift } from './bits'

const rate = (k: number, n: number): Rate => ({ k, n, p: k / n, lo: Math.max(0, k / n - 0.1), hi: Math.min(1, k / n + 0.1), confidence: 'medium' })
const area = (k: number, n: number, radius = 800): AreaRate => ({ ...rate(k, n), radius })
const chip = (r: Rate, base: Rate, ar: AreaRate, radius = 320) =>
  renderToStaticMarkup(<Lift lift={r.p / base.p} baseline={base} area={ar} areaLift={r.p / ar.p} radius={radius} />).replace(/<!-- -->/g, '')
const text = (html: string) => html.replace(/<[^>]+>/g, '')

describe('the map-standard chip follows the smaller lift', () => {
  it('the Lobby case: own-circle lift 1.75, area lift 1.02, reads map-standard within 8 m', () => {
    const html = chip(rate(65, 79), rate(470, 1000), area(810, 1000))
    expect(text(html)).toBe('Map-standard · 1.0× league within 8 m')
  })
  it('a spot-only setup whose area lift is under 1.25 is map-standard', () => {
    expect(text(chip(rate(50, 79), rate(200, 1000), area(600, 1000)))).toBe('Map-standard · 1.1× league within 8 m')
  })
  it('spot-only, team-specific and between read as before', () => {
    expect(text(chip(rate(50, 79), rate(148, 1000), area(400, 1000)))).toBe('Spot, not area · 1.6× league within 8 m')
    expect(text(chip(rate(50, 79), rate(41, 1000), area(187, 1000)))).toBe('Team-specific · 3.4× league within 8 m')
    expect(text(chip(rate(50, 79), rate(350, 1000), area(420, 1000)))).toBe('1.5× league within 8 m')
  })
  it('a one-circle setup under 1.25 reads map-standard with its multiple', () => {
    const html = renderToStaticMarkup(<Lift lift={1.1} baseline={rate(500, 1000)} area={area(500, 1000, 1350)} areaLift={1.1} radius={1350} />)
    expect(text(html.replace(/<!-- -->/g, ''))).toBe('Map-standard · 1.1× league')
  })
})
