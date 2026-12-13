// Every team rate printed on a bar carries its count and 95% interval (SELF_REVIEW issue 43). Static render, no API.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { Rate } from '../api'
import { HBar } from './Operator'

describe('HBar', () => {
  it('prints the share, the count and the 95% CI', () => {
    const r: Rate = { k: 16, n: 25, p: 0.64, lo: 0.24, hi: 0.91, confidence: 'low' }
    const html = renderToStaticMarkup(<HBar label="Full buy" r={r} />).replace(/<!-- -->/g, '')
    expect(html).toContain('64% · 16/25<span class="ci-line">95% CI 24%–91%</span>')
  })

  it('says "no rounds" for an empty rate', () => {
    expect(renderToStaticMarkup(<HBar label="Eco" r={{ k: 0, n: 0, p: 0, lo: 0, hi: 1, confidence: 'insufficient' }} />)).toContain('no rounds')
  })
})
