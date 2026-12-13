// The board's league summary (SELF_REVIEW issue 50): lines from the analysis, or its one-line empty state, in the
// evidence column. Synthetic data; static HTML, no browser and no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { LeagueSummaryPanel } from './Tendencies'

const RULE = 'A setup at twice the league or more in both its circles …'

describe('league summary panel (issue 50)', () => {
  it('prints each line with its title and counts, as buttons that pick the finding', () => {
    const html = renderToStaticMarkup(<LeagueSummaryPanel s={{ rule: RULE, empty: null, lines: [
      { id: 'setup:x', title: 'Shear at attacker spawn', text: "63% (50/79) against other teams' 19% (673/3601) within 8 m" },
      { id: 'duel:y', title: 'Opening duels at A Top', text: "8% (11/134) against other teams' 2% (52/2150)" },
    ] }} onPick={() => {}} />)
    expect(html).toContain('class="panel league-summary"')
    expect(html).toContain(`<h4 title="${RULE}">Differs from the league here</h4>`)
    expect(html).toContain('<button class="linklike"><b>Shear at attacker spawn</b> <span class="ledger">63% (50/79) against other teams&#x27; 19% (673/3601) within 8 m</span></button>')
    expect(html.match(/<li>/g)).toHaveLength(2)
  })

  it('says so in one line when nothing qualifies', () => {
    const html = renderToStaticMarkup(<LeagueSummaryPanel s={{ rule: RULE, lines: [], empty: 'Nothing on this map clears its league test.' }} onPick={() => {}} />)
    expect(html).toContain('<p class="muted" style="margin:0;font-size:13px">Nothing on this map clears its league test.</p>')
    expect(html).not.toContain('<ul>')
  })
})
