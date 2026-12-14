// Self-scout addresses the team (SELF_REVIEW issue 55): the Attack view's header and text say "you" in self-scout and
// "they" when scouting. Static render before any data arrives (effects do not run), so no API call is made.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { MapGeom } from '../api'
import { person } from '../format'
import type { Async } from '../hooks'
import { Attack } from './Attack'

const geom: Async<MapGeom> = { data: null, error: null, loading: true, reload: () => {} }
const attack = (selfScout: boolean) =>
  renderToStaticMarkup(<Attack team="T-TEST" map="testmap" lastN={null} geom={geom} onRound={() => {}} selfScout={selfScout} />)
    .replace(/<!-- -->/g, '')

describe('person', () => {
  it('is "they" when scouting and "you" in self-scout', () => {
    expect(person(false)).toEqual({ they: 'they', their: 'their', They: 'They', Their: 'Their', Them: 'Them' })
    expect(person(true)).toEqual({ they: 'you', their: 'your', They: 'You', Their: 'Your', Them: 'You' })
  })
})

describe('the Attack header (issue 55)', () => {
  it('reads "Where you hit" in self-scout', () => {
    const html = attack(true)
    expect(html).toContain('>Where you hit</h2>')
    expect(html).not.toContain('Where they hit')
  })
  it('reads "Where they hit" when scouting', () => {
    expect(attack(false)).toContain('>Where they hit</h2>')
  })
})
