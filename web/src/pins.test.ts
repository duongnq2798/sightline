// Pin keys, toggle, refresh and the stored-pin shape check (SELF_REVIEW issue 42). Synthetic findings only.
import { describe, expect, it } from 'vitest'
import type { Finding } from './api'
import { finding } from './testkit'
import { isFindingShape, isPinned, keyOf, mergeRefreshed, pinKey, pinState, readPins, staleScopes, togglePin, unpin, type Analysis, type Pin, type PinScope } from './pins'

const A: PinScope = { team: 'T1', map: 'mapone', selfScout: false, lastN: null }
const B: PinScope = { team: 'T1', map: 'maptwo', selfScout: false, lastN: null }
const NOW: Analysis = { version: 36, builtAt: '2026-12-12T00:00:00Z' }
const pin = (s: PinScope, f: Finding, over: Partial<Pin> = {}): Pin => ({ ...togglePin([], s, 'Team One', f, NOW, '2026-12-13T10:00:00Z')[0], ...over })

describe('pin keys', () => {
  it('include team, map, self-scout and scope with the id', () => {
    expect(pinKey(A, 'op:defender:usage')).toBe('T1|mapone|opp|all|op:defender:usage')
    expect(pinKey({ ...A, selfScout: true, lastN: 10 }, 'x')).toBe('T1|mapone|self|10|x')
  })

  it('let two team-maps with the same finding id pin and unpin independently', () => {
    const f = finding('op:defender:usage')
    let ps = togglePin([], A, 'Team One', f, NOW, 't')
    expect(isPinned(ps, A, f)).toBe(true)
    expect(isPinned(ps, B, f)).toBe(false) // the other map's finding with the same id is not shown as pinned
    ps = togglePin(ps, B, 'Team One', finding('op:defender:usage', { title: 'other map' }), NOW, 't')
    expect(ps).toHaveLength(2)
    ps = togglePin(ps, B, 'Team One', f, NOW, 't') // unpinning B leaves A
    expect(ps.map((p) => p.map)).toEqual(['mapone'])
    expect(unpin(togglePin(ps, B, 'Team One', f, NOW, 't'), pinKey(A, f.id)).map((p) => p.map)).toEqual(['maptwo'])
  })

  it('pin the same finding under two Games scopes separately', () => {
    const f = finding('s1')
    const ps = togglePin(togglePin([], A, 'Team One', f, NOW, 't'), { ...A, lastN: 10 }, 'Team One', f, NOW, 't')
    expect(ps.map(keyOf)).toEqual(['T1|mapone|opp|all|s1', 'T1|mapone|opp|10|s1'])
    expect(ps[1].lastN).toBe(10)
  })

  it('record the scope, the analysis version and the data build', () => {
    const p = pin({ ...A, lastN: 20 }, finding('s1'))
    expect([p.lastN, p.analysisVersion, p.builtAt, p.status, p.teamName]).toEqual([20, 36, '2026-12-12T00:00:00Z', 'current', 'Team One'])
  })
})

describe('refresh', () => {
  it('marks a pin from another analysis version or data build stale, once per scope', () => {
    const ps = [pin(A, finding('a'), { analysisVersion: 34 }), pin(A, finding('b'), { analysisVersion: 34 }), pin(B, finding('c'))]
    expect(ps.map((p) => pinState(p, NOW))).toEqual(['stale', 'stale', 'current'])
    expect(pinState(pin(B, finding('c'), { builtAt: 'older' }), NOW)).toBe('stale')
    expect(staleScopes(ps, NOW)).toEqual([A])
  })

  it('replaces a stale copy with the current finding and marks a missing one', () => {
    const old = finding('wall', { rate: { k: 30, n: 41, p: 30 / 41, lo: 0.58, hi: 0.84, confidence: 'high' } })
    const ps = [pin(A, old, { analysisVersion: 34 }), pin(A, finding('gone'), { analysisVersion: 34 }), pin(B, finding('wall'), { analysisVersion: 34 })]
    const out = mergeRefreshed(ps, A, [finding('wall'), finding('new')], NOW)
    expect(out[0].finding.rate.lo).toBe(0.44)
    expect([pinState(out[0], NOW), pinState(out[1], NOW), pinState(out[2], NOW)]).toEqual(['current', 'missing', 'stale'])
    expect(out[1].finding.title).toBe('Finding gone') // the title is kept for the note
    expect(out).toHaveLength(3) // nothing new is pinned, and the other scope is untouched
  })

  it('refreshes a pinned Operator usage finding to its title without the rate (issue 46)', () => {
    const old = finding('op:defender:usage', { title: 'Operator on defense: 32% of rounds' })
    const out = mergeRefreshed([pin(A, old, { analysisVersion: 38 })], A,
      [finding('op:defender:usage', { title: 'Operator on defense', rate_label_short: 'rounds with an Operator bought' })], NOW)
    expect(out[0].finding.title).toBe('Operator on defense')
    expect(out[0].finding.rate_label_short).toBe('rounds with an Operator bought')
    expect(pinState(out[0], NOW)).toBe('current')
  })
})

describe('reading stored pins', () => {
  it('drops a malformed pin and counts it', () => {
    const good = pin(A, finding('ok'))
    const broken = { ...pin(B, finding('bad')), finding: { ...finding('bad'), layer: null } }
    const r = readPins([good, broken, 'junk', { team: 'T1' }])
    expect(r.pins.map(keyOf)).toEqual([keyOf(good)])
    expect(r.dropped).toBe(3)
    expect(readPins({ not: 'a list' })).toEqual({ pins: [], dropped: 1 })
    expect(readPins(null)).toEqual({ pins: [], dropped: 0 })
  })

  it('checks the rate and layer the sheet reads', () => {
    expect(isFindingShape(finding('x'))).toBe(true)
    expect(isFindingShape({ ...finding('x'), rate: { k: 1, n: 2 } })).toBe(false)
    expect(isFindingShape({ ...finding('x'), layer: { type: 'unknown' } })).toBe(false)
  })

  it('keeps a stored pin of every layer the app draws (issue 58)', () => {
    for (const type of ['setup', 'operator', 'operator_cluster', 'operator_axis', 'plants', 'duel']) {
      const p = pin(A, { ...finding('x'), layer: { ...finding('x').layer, type } as Finding['layer'] })
      expect(readPins([p]), type).toMatchObject({ pins: [{ team: 'T1' }], dropped: 0 })
    }
  })

  it('migrates an old-shape pin: all games, legacy, stale so it is refreshed', () => {
    const old = { finding: finding('wall'), team: 'T1', teamName: 'Team One', map: 'mapone', selfScout: false, pinnedAt: '2026-12-12T09:00:00Z' }
    const { pins: [p], dropped } = readPins([old])
    expect(dropped).toBe(0)
    expect([p.lastN, p.legacy, p.analysisVersion, p.status, pinState(p, NOW)]).toEqual([null, true, null, 'current', 'stale'])
    expect(readPins([p]).pins[0].legacy).toBe(true) // still marked after it is written back
  })

  it('keeps the first of two stored pins with the same key', () => {
    expect(readPins([pin(A, finding('x')), pin(A, finding('x', { title: 'dup' }))]).pins.map((p) => p.finding.title)).toEqual(['Finding x'])
  })
})
