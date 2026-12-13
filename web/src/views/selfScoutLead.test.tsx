// The self-scout lead-in is true for what the note says (SELF_REVIEW issue 48): "Vary it" only when the note names
// other teams' counted spot. Synthetic findings; static HTML, no browser and no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { Finding } from '../api'
import { EvidencePanel } from '../components/FindingViews'
import { selfScoutLead } from '../format'
import { mergeRefreshed, togglePin, type Analysis, type PinScope } from '../pins'
import { finding } from '../testkit'
import { MatchSheet } from './MatchSheet'

const NOW: Analysis = { version: 40, builtAt: '2026-12-14T00:00:00Z' }
const SELF: PinScope = { team: 'T1', map: 'mapone', selfScout: true, lastN: null }
const NOTES: Record<string, [Finding['self_scout_kind'], string]> = {
  alt: ['tell_alternative', "An opponent scouting you would see X. Other teams' most-used X spot … is at B Main: 24 of 70 comparable rounds (34%), by 3 teams."],
  none: ['tell', 'An opponent scouting you would see X. No other X spot … clears the bar …, so there is no counted alternative to name.'],
  std: ['map_standard', 'An opponent scouting you would see X, but other teams do the same in 81% of comparable rounds (81/100). No other X spot … clears the bar.'],
  lean: ['tell', 'Your full-buy site choice is 62% C site; an opponent can stack it.'],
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

describe('the lead-in is not repeated by the note (issue 51)', () => {
  // The lead-in's words, and the openings the analysis wrote before version 41.
  const SAID = /^(vary it|a tell|little to read|this is a tell|most teams do this)/i

  it('no note starts with the words its lead-in says, on the sheet or in the panel', () => {
    for (const [id, [kind, note]] of Object.entries(NOTES)) {
      expect(note, id).not.toMatch(SAID)
      const html = sheet(finding(id, { self_scout_note: note, self_scout_kind: kind }))
      const lead = selfScoutLead(kind)
      expect(html).not.toContain(`${lead}: ${lead}`)
      expect(html).not.toMatch(/<b>[^<]*: <\/b>(This is a tell|Most teams do this)/)
      const panel = renderToStaticMarkup(<EvidencePanel f={finding(id, { self_scout_note: note, self_scout_kind: kind })} onRound={() => {}} selfScout />)
      expect(panel).toMatch(new RegExp(`<b>Self-scout · ${lead}</b>(?!This is a tell|Most teams do this)`))
    }
  })

  it('a pin stored before the kind existed keeps its old text and the neutral lead-in', () => {
    const old = 'This is a tell: an opponent scouting you would see X.'
    const html = sheet(finding('old', { self_scout_note: old }))
    expect(html).toContain(`<b>Self-scout: </b>${old}`)
  })

  it('a refreshed pin shows the new text and its lead-in', () => {
    const stale = togglePin([], SELF, 'Team One', finding('s', { self_scout_note: 'This is a tell: an opponent scouting you would see X.' }),
      { version: 40, builtAt: NOW.builtAt }, 't')
    const fresh = finding('s', { self_scout_note: 'An opponent scouting you would see X.', self_scout_kind: 'tell' })
    const [p] = mergeRefreshed(stale, SELF, [fresh], NOW)
    const html = renderToStaticMarkup(<MatchSheet items={[p]} unpin={() => {}} clear={() => {}} analysis={NOW} source="starter" />).replace(/<!-- -->/g, '')
    expect(html).toContain('<b>A tell: </b>An opponent scouting you would see X.')
    expect(html).not.toContain('This is a tell')
  })
})
