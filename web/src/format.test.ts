// The helpers that print every number a reader sees (SELF_REVIEW issue 31). Inputs are made up.
import { describe, expect, it } from 'vitest'
import type { Rate } from './api'
import { ci, clock, clockRange, frac, metres, metres1, pct, rateText, roundsShown, spawnAxis } from './format'
import table from './pct_cases.json'

const DASH = '–' // en dash
const MINUS = '−'
const rate = (k: number, n: number, lo: number, hi: number): Rate => ({ k, n, p: k / n, lo, hi, confidence: 'medium' })

describe('pct', () => {
  it('prints a dash for a missing value', () => {
    expect(pct(null)).toBe(DASH)
    expect(pct(undefined)).toBe(DASH)
  })
  it('prints 0 and 1 as whole percents', () => {
    expect(pct(0)).toBe('0%')
    expect(pct(1)).toBe('100%')
  })
  it('never prints a non-zero rate as 0%', () => {
    expect(pct(0.005)).toBe('0.5%')
    expect(pct(0.001)).toBe('0.1%')
    expect(pct(0.0004)).toBe('<0.1%')
    expect(pct(0.0095)).toBe('1%')
  })
  it('never prints a rate short of 1 as 100%', () => {
    expect(pct(0.995)).toBe('99.5%')
    expect(pct(199 / 200)).toBe('99.5%')
    expect(pct(0.999)).toBe('99.9%')
    expect(pct(0.9996)).toBe('>99.9%')
    expect(pct(0.994)).toBe('99%')
  })
  it('rounds to the nearest whole percent in between', () => {
    expect(pct(0.125)).toBe('13%')
    expect(pct(14 / 16)).toBe('88%')
  })
})

describe('pct on the case table shared with findings._pct in Python (issue 32)', () => {
  it.each(table.cases as [number | null, string][])('pct(%s) is %s', (p, printed) => {
    expect(pct(p)).toBe(printed)
  })
})

describe('ci and frac', () => {
  it('joins the interval with an en dash', () => {
    expect(ci(rate(14, 16, 0.64, 0.97))).toBe(`64%${DASH}97%`)
    expect(ci(rate(0, 6, 0, 0.39))).toBe(`0%${DASH}39%`)
    expect(ci(rate(6, 6, 0.61, 1))).toBe(`61%${DASH}100%`)
  })
  it('prints k/n', () => {
    expect(frac(rate(14, 16, 0.64, 0.97))).toBe('14/16')
  })
})

describe('clock', () => {
  it('prints a dash for a missing time', () => {
    expect(clock(null)).toBe(DASH)
    expect(clock(undefined)).toBe(DASH)
  })
  it('prints round time as m:ss, rounded to the second', () => {
    expect(clock(0)).toBe('0:00')
    expect(clock(4.4)).toBe('0:04')
    expect(clock(59.6)).toBe('1:00')
    expect(clock(95)).toBe('1:35')
  })
  it('prints the buy phase as negative seconds', () => {
    expect(clock(-15.2)).toBe(`buy ${MINUS}15s`)
  })
})

describe('clockRange', () => {
  it('prints a dash when either end is missing', () => {
    expect(clockRange(null, 5)).toBe(DASH)
    expect(clockRange(5, undefined)).toBe(DASH)
  })
  it('keeps a buy-phase range in seconds', () => {
    expect(clockRange(-15.2, -6)).toBe(`buy ${MINUS}15s to ${MINUS}6s`)
  })
  it('joins round times and mixed ranges with "to"', () => {
    expect(clockRange(4, 12)).toBe('0:04 to 0:12')
    expect(clockRange(-3, 5)).toBe(`buy ${MINUS}3s to 0:05`)
  })
})

describe('roundsShown', () => {
  it('says when a list was capped', () => {
    expect(roundsShown(40, 79)).toBe('showing 40 of 79 rounds')
    expect(roundsShown(40, 79, 'plants')).toBe('showing 40 of 79 plants')
  })
  it('prints the count alone when nothing was cut', () => {
    expect(roundsShown(12)).toBe('12 rounds')
    expect(roundsShown(12, null)).toBe('12 rounds')
    expect(roundsShown(12, 12)).toBe('12 rounds')
  })
})

describe('spawnAxis', () => {
  it('prints a dash for a missing value', () => {
    expect(spawnAxis(null)).toBe(DASH)
    expect(spawnAxis(undefined)).toBe(DASH)
  })
  it('states the share of the spawn-to-spawn distance, ends included', () => {
    expect(spawnAxis(0)).toBe('0% of the way from their spawn to the enemy spawn')
    expect(spawnAxis(0.425)).toBe('43% of the way from their spawn to the enemy spawn')
    expect(spawnAxis(1)).toBe('100% of the way from their spawn to the enemy spawn')
  })
  it('names positions off the 0–1 scale instead of printing a percent', () => {
    expect(spawnAxis(-0.01)).toBe('behind their own spawn')
    expect(spawnAxis(1.01)).toBe('past the enemy spawn')
  })
})

describe('metres', () => {
  it('prints a dash for a missing distance', () => {
    expect(metres(null)).toBe(DASH)
    expect(metres(undefined)).toBe(DASH)
  })
  it('rounds centimetres to whole metres', () => {
    expect(metres(0)).toBe('0 m')
    expect(metres(149)).toBe('1 m')
    expect(metres(1450)).toBe('15 m')
  })
})

describe('rateText and metres1 (issue 43)', () => {
  it('prints a team rate with its count and 95% CI', () => {
    expect(rateText(rate(16, 25, 0.24, 0.91))).toBe(`64% (16/25, 95% CI 24%${DASH}91%)`)
  })

  it('prints a radius to one decimal without a trailing zero', () => {
    expect(metres1(320)).toBe('3.2 m')
    expect(metres1(800)).toBe('8 m')
    expect(metres1(1349)).toBe('13.5 m')
  })
})
