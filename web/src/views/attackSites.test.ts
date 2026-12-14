// Attack view site marks (SELF_REVIEW issue 57): one size for every site, so a wide plant cluster is never drawn as
// a larger share; the shading follows the plant share, which is also printed. Synthetic sites only.
import { describe, expect, it } from 'vitest'
import { siteMarks } from './Attack'

const sites = [{ id: 'A', radius: 1400 }, { id: 'B', radius: 500 }, { id: 'C', radius: 700 }]

describe('siteMarks', () => {
  it('draws every site the same size, whatever its cluster spread', () => {
    // Cloud9 Haven full buy: A 22% with a wide cluster, C 62% with a tight one.
    const m = siteMarks(sites, { A: 0.22, B: 0.16, C: 0.62 }, 20)
    expect(new Set(m.map((s) => s.r)).size).toBe(1)
    expect(m.find((s) => s.id === 'C')!.opacity).toBeGreaterThan(m.find((s) => s.id === 'A')!.opacity)
  })
  it('keeps a readable minimum size and shades a site with no plants faintly', () => {
    const m = siteMarks(sites, {}, 1000)
    expect(m.every((s) => s.r === 6)).toBe(true)
    expect(m.every((s) => s.opacity === 0.08)).toBe(true)
  })
})
