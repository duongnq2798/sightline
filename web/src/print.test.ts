// The printed match sheet (SELF_REVIEW issue 61). Paper is narrower than the 820 px phone breakpoint, so without its own
// layout the print fell back to the phone's: one screen-wide map per page, four A4 pages for two pins.
/// <reference types="node" />
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const css = readFileSync(new URL('./styles.css', import.meta.url), 'utf8')
const print = css.slice(css.lastIndexOf('@media print'))
const rule = (selector: string) => {
  const at = print.indexOf(`${selector} {`)
  return at < 0 ? '' : print.slice(at, print.indexOf('}', at))
}

describe('print styles', () => {
  it('come after every responsive rule, so they win at paper width', () => {
    expect(css.lastIndexOf('@media print')).toBeGreaterThan(css.lastIndexOf('@media (max-width'))
  })
  it('keep the map beside the text', () => {
    expect(rule('.sheet-item')).toMatch(/grid-template-columns: \d+px 1fr/)
  })
  it('let the sheet run over pages instead of scrolling inside the screen height', () => {
    const app = rule('.app, .app > main')
    expect(app).toContain('height: auto')
    expect(app).toContain('overflow: visible')
  })
})
