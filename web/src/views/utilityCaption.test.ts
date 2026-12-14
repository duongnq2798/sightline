// The Utility map caption counts its setups in the right number (SELF_REVIEW issue 57). No render, no API.
import { describe, expect, it } from 'vitest'
import { setupsCaption } from './Utility'

describe('setupsCaption', () => {
  it('is singular for one setup', () => {
    expect(setupsCaption(1)).toBe('1 MOST CONSISTENT SETUP · CLICK IT TO ISOLATE')
  })
  it('is plural otherwise', () => {
    expect(setupsCaption(0)).toBe('0 MOST CONSISTENT SETUPS')
    expect(setupsCaption(7)).toBe('7 MOST CONSISTENT SETUPS · CLICK ONE TO ISOLATE')
  })
})
