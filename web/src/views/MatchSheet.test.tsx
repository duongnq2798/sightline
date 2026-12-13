// The match sheet (SELF_REVIEW issue 42): the first render tests of a view. Static HTML, no browser, no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { finding } from '../testkit'
import { togglePin, type Analysis, type Pin, type PinScope } from '../pins'
import { MatchSheet, PinBoundary } from './MatchSheet'

const DASH = '–'
const NOW: Analysis = { version: 36, builtAt: '2026-12-12T08:00:00Z' }
const S: PinScope = { team: 'T1', map: 'mapone', selfScout: false, lastN: null }
const pin = (s: PinScope, over: Partial<Pin> = {}, id = 'wall'): Pin =>
  ({ ...togglePin([], s, 'Team One', finding(id), NOW, '2026-12-11T10:00:00Z')[0], ...over })
const render = (items: Pin[], extra: Partial<Parameters<typeof MatchSheet>[0]> = {}) =>
  renderToStaticMarkup(<MatchSheet items={items} unpin={() => {}} clear={() => {}} analysis={NOW} source="starter" {...extra} />).replace(/<!-- -->/g, '')

describe('MatchSheet', () => {
  it('prints the current finding with its interval', () => {
    const html = render([pin(S)])
    expect(html).toContain('Statement of wall.')
    expect(html).toContain(`30/41 defense rounds · 73% · 95% CI 44%${DASH}90%`)
    expect(html).not.toContain('Last 10 games')
  })

  it('prints the Games scope when it is not All', () => {
    expect(render([pin({ ...S, lastN: 10 })])).toContain('>Last 10 games</span>')
  })

  it('says a finding the current analysis no longer produces is not one, without numbers', () => {
    const html = render([pin(S, { status: 'missing' })])
    expect(html).toContain('Finding wall')
    expect(html).toContain('No longer a finding in the current analysis (pinned 2026-12-11).')
    expect(html).not.toContain('30/41')
    expect(html).not.toContain('95% CI')
    expect(html).not.toContain('Statement of wall.')
    expect(html).toContain('aria-label="Remove “Finding wall” from the sheet"')
  })

  it('never prints a stale copy as current', () => {
    const stale = pin(S, { analysisVersion: 34 })
    const html = render([stale])
    expect(html).toContain('Updating to the current analysis…')
    expect(html).not.toContain('95% CI')
    expect(render([stale], { failedScopes: ['T1|mapone|opp|all'] })).toContain('the current one could not be loaded, so its old numbers are not printed')
  })

  it('calls the date the data build and gives the analysis version', () => {
    const html = render([pin(S)])
    expect(html).toContain('data built 2026-12-12 · analysis version 36')
    expect(html).not.toContain('analysis built')
  })

  it('says how many unreadable stored pins were removed', () => {
    expect(render([], { dropped: 2 })).toContain('2 stored pins could not be read')
    expect(render([pin(S)], { dropped: 1 })).toContain('1 stored pin could not be read')
  })

  it('notes a migrated pin is shown for all games', () => {
    expect(render([pin(S, { legacy: true })])).toContain('Pinned before the Games scope was recorded; shown for all games.')
  })
})

describe('PinBoundary', () => {
  it('shows a removable note in place of an item that fails to render', () => {
    const Bad = (): never => { throw new Error('bad pin') }
    // renderToStaticMarkup does not run error boundaries, so check the fallback the boundary renders once failed.
    const b = new PinBoundary({ children: <Bad />, onRemove: () => {} })
    b.state = PinBoundary.getDerivedStateFromError()
    const html = renderToStaticMarkup(<>{b.render()}</>)
    expect(html).toContain('This pinned finding could not be shown')
    expect(html).toContain('Remove it from the sheet')
  })
})
