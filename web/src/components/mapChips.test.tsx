// The map chip row says how many maps are out of view (SELF_REVIEW issue 57). Pure functions and a static render.
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { MapChips, hiddenAfter, moreLabel } from './MapChips'

describe('hiddenAfter', () => {
  it('counts the chips that end past the visible right edge', () => {
    // Twelve chips of 80 px with 8 px gaps in a 620 px row: the 8th ends at 696.
    const rights = Array.from({ length: 12 }, (_, i) => i * 88 + 80)
    expect(hiddenAfter(rights, 620)).toBe(5)
    expect(hiddenAfter(rights, 2000)).toBe(0)
    expect(hiddenAfter(rights, 1048)).toBe(0) // the last chip ends exactly at the edge
    expect(hiddenAfter(rights, 1047.5)).toBe(0) // sub-pixel slack
  })
})

describe('moreLabel', () => {
  it('names the hidden maps in the right number, or nothing', () => {
    expect(moreLabel(0)).toBeNull()
    expect(moreLabel(1)).toBe('+1 map')
    expect(moreLabel(3)).toBe('+3 maps')
  })
})

describe('MapChips', () => {
  it('renders the chips in one labelled group, with no button before anything is measured', () => {
    const html = renderToStaticMarkup(<MapChips><button>Ascent</button><button>Split</button></MapChips>)
    expect(html).toContain('<div class="chips" role="group" aria-label="Map"><button>Ascent</button><button>Split</button></div>')
    expect(html).not.toContain('chips-more')
  })
})
