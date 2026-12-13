// The self-scout lead-in is true for what the note says (SELF_REVIEW issue 48): "Vary it" only when the note names
// other teams' counted spot. Synthetic findings; static HTML, no browser and no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { Finding } from '../api'
import { EvidencePanel } from '../components/FindingViews'
import { selfScoutLead } from '../format'
import { togglePin, type Analysis, type PinScope } from '../pins'
import { finding } from '../testkit'
import { MatchSheet } from './MatchSheet'

const NOW: Analysis = { version: 40, builtAt: '2026-12-14T00:00:00Z' }
const SELF: PinScope = { team: 'T1', map: 'mapone', selfScout: true, lastN: null }
const NOTES: Record<string, [Finding['self_scout_kind'], string]> = {
  alt: ['tell_alternative', "This is a tell: an opponent scouting you would see X. Other teams' most-used X spot … is at B Main: 24 of 70 comparable rounds (34%), by 3 teams."],
  none: ['tell', 'This is a tell: an opponent scouting you would see X. No other X spot … clears the bar …, so there is no counted alternative to name.'],
  std: ['map_standard', 'Most teams do this: an opponent scouting you would see X, but other teams do the same in 81% of comparable rounds (81/100), so it gives them little to read. No other X spot … clears the bar.'],
}
const sheet = (f: Finding) =>
  renderToStaticMarkup(<MatchSheet items={togglePin([], SELF, 'Team One', f, NOW, '2026-12-14T10:00:00Z')} unpin={() => {}} clear={() => {}} analysis={NOW} source="starter" />).replace(/<!-- -->/g, '')

describe('self-scout lead-in (issue 48)', () => {
  it('maps each kind to a true lead-in, and an old pin without a kind to a neutral one', () => {
    expect(selfScoutLead('tell_alternative')).toBe('Vary it')
    expect(selfScoutLead('tell')).toBe('A tell')
    expect(selfScoutLead('map_standard')).toBe('Little to read')
    expect(selfScoutLead(undefined)).toBe('Self-scout')
  })

  it('the match sheet says "Vary it:" only for a note that names an alternative', () => {
    for (const [id, [kind, note]] of Object.entries(NOTES)) {
      const html = sheet(finding(id, { self_scout_note: note, self_scout_kind: kind }))
      expect(html).toContain(`<b>${selfScoutLead(kind)}: </b>${note.replace(/'/g, '&#x27;')}`)
      expect(html.includes('Vary it:')).toBe(kind === 'tell_alternative')
    }
  })

  it('the Finding panel heads the note with the same words', () => {
    for (const [id, [kind, note]] of Object.entries(NOTES)) {
      const html = renderToStaticMarkup(<EvidencePanel f={finding(id, { self_scout_note: note, self_scout_kind: kind })} onRound={() => {}} selfScout />)
      expect(html).toContain(`<b>Self-scout · ${selfScoutLead(kind)}</b>`)
    }
    const old = renderToStaticMarkup(<EvidencePanel f={finding('old', { self_scout_note: 'A note.' })} onRound={() => {}} selfScout />)
    expect(old).toContain('<b>Self-scout</b>A note.')
  })
})
