// Pins for the match sheet (SELF_REVIEW issue 42). Pure functions only: no React, no fetch, no storage, so every
// rule here is tested directly (pins.test.ts).
//
// A finding id is unique only within one team, map, self-scout setting and Games scope ("op:defender:usage" is on
// almost every team-map), so a pin is keyed by all of them together. A pin also records the analysis version and
// data build it was copied under; when either differs from the running app's, the sheet re-fetches that scope's
// findings and replaces the copy, or marks the pin as no longer a finding.
import type { Finding, LastN } from './api'

/** What a finding id is unique within. */
export interface PinScope { team: string; map: string; selfScout: boolean; lastN: LastN }

/** The analysis a pin's copy came from: ANALYSIS_VERSION and the store's build stamp (/api/meta). */
export interface Analysis { version: number | null; builtAt: string | null }

export interface Pin extends PinScope {
  finding: Finding
  teamName: string
  pinnedAt: string
  analysisVersion: number | null
  builtAt: string | null
  /** 'missing': the current analysis no longer produces a finding with this id for this scope. */
  status: 'current' | 'missing'
  /** Pinned before the Games scope was recorded (an old stored pin): read as all games. */
  legacy?: boolean
}

/** How the sheet should treat a pin now. */
export type PinState = 'current' | 'stale' | 'missing'

const LAST_N: readonly LastN[] = [null, 10, 20]

export function scopeKey(s: PinScope): string {
  return [s.team, s.map, s.selfScout ? 'self' : 'opp', s.lastN ?? 'all'].join('|')
}

export function pinKey(s: PinScope, findingId: string): string {
  return `${scopeKey(s)}|${findingId}`
}

export const keyOf = (p: Pin): string => pinKey(p, p.finding.id)

export function isPinned(pins: Pin[], s: PinScope, f: Finding): boolean {
  const k = pinKey(s, f.id)
  return pins.some((p) => keyOf(p) === k)
}

/** Pin the finding for this scope, or unpin it if it is already pinned for this scope. Other scopes are untouched. */
export function togglePin(pins: Pin[], s: PinScope, teamName: string, f: Finding, a: Analysis, now: string): Pin[] {
  const k = pinKey(s, f.id)
  if (pins.some((p) => keyOf(p) === k)) return pins.filter((p) => keyOf(p) !== k)
  return [...pins, { team: s.team, map: s.map, selfScout: s.selfScout, lastN: s.lastN, finding: f, teamName, pinnedAt: now,
    analysisVersion: a.version, builtAt: a.builtAt, status: 'current' }]
}

export function unpin(pins: Pin[], key: string): Pin[] {
  return pins.filter((p) => keyOf(p) !== key)
}

/** Stale when the pin was copied under another analysis version or data build than the running one. */
export function pinState(p: Pin, a: Analysis): PinState {
  if (p.analysisVersion !== a.version || p.builtAt !== a.builtAt) return 'stale'
  return p.status === 'missing' ? 'missing' : 'current'
}

/** The scopes whose findings must be fetched to refresh the stale pins, one per scope. */
export function staleScopes(pins: Pin[], a: Analysis): PinScope[] {
  const out = new Map<string, PinScope>()
  for (const p of pins) {
    if (pinState(p, a) === 'stale') out.set(scopeKey(p), { team: p.team, map: p.map, selfScout: p.selfScout, lastN: p.lastN })
  }
  return [...out.values()]
}

/** Replace every pin of scope ``s`` with the current finding of its id from ``findings`` (the scope's current
 * findings), or keep its old copy marked 'missing' when the id is no longer produced. Either way the pin is now
 * stamped with the current analysis, so it is not fetched again until the analysis changes. */
export function mergeRefreshed(pins: Pin[], s: PinScope, findings: Finding[], a: Analysis): Pin[] {
  const sk = scopeKey(s)
  const byId = new Map(findings.map((f) => [f.id, f]))
  return pins.map((p) => {
    if (scopeKey(p) !== sk) return p
    const f = byId.get(p.finding.id)
    return f ? { ...p, finding: f, status: 'current' as const, analysisVersion: a.version, builtAt: a.builtAt }
      : { ...p, status: 'missing' as const, analysisVersion: a.version, builtAt: a.builtAt }
  })
}

// --- reading stored pins ---------------------------------------------------------------------------------------

const LAYERS = ['setup', 'operator', 'operator_cluster', 'operator_axis', 'plants', 'duel'] // every Layer type in api.ts
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v)
const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)
const isStr = (v: unknown): v is string => typeof v === 'string'

/** Enough of the Finding shape for the sheet to render it: id, title, statement, side, a rate with its counts,
 * interval and label, and a layer of a known type. Anything less is not rendered. */
export function isFindingShape(v: unknown): v is Finding {
  if (!isObj(v) || !isStr(v.id) || !isStr(v.title) || !isStr(v.statement) || !isStr(v.side) || !isStr(v.rate_label)) return false
  const r = v.rate
  if (!isObj(r) || !isNum(r.k) || !isNum(r.n) || !isNum(r.p) || !isNum(r.lo) || !isNum(r.hi) || !isStr(r.confidence)) return false
  return isObj(v.layer) && isStr(v.layer.type) && LAYERS.includes(v.layer.type)
}

/** Stored pins, read defensively. A pin in the old shape (no Games scope, no analysis version) is migrated: read as
 * all games, marked ``legacy``, and stale, so the sheet refreshes it. An entry that fails the shape check is dropped
 * and counted, so the sheet can say so; a repeated key keeps the first. */
export function readPins(raw: unknown): { pins: Pin[]; dropped: number } {
  if (!Array.isArray(raw)) return { pins: [], dropped: raw == null ? 0 : 1 }
  const pins: Pin[] = []
  const seen = new Set<string>()
  let dropped = 0
  for (const e of raw) {
    if (!isObj(e) || !isFindingShape(e.finding) || !isStr(e.team) || !isStr(e.map) || typeof e.selfScout !== 'boolean') {
      dropped++
      continue
    }
    const hasScope = 'lastN' in e
    const lastN = LAST_N.includes(e.lastN as LastN) ? (e.lastN as LastN) : null
    const p: Pin = {
      team: e.team, map: e.map, selfScout: e.selfScout, lastN,
      finding: e.finding, teamName: isStr(e.teamName) ? e.teamName : e.team,
      pinnedAt: isStr(e.pinnedAt) ? e.pinnedAt : '',
      analysisVersion: isNum(e.analysisVersion) ? e.analysisVersion : null,
      builtAt: isStr(e.builtAt) ? e.builtAt : null,
      status: e.status === 'missing' ? 'missing' : 'current',
      ...((!hasScope || e.legacy === true) ? { legacy: true } : {}),
    }
    const k = keyOf(p)
    if (seen.has(k)) continue
    seen.add(k)
    pins.push(p)
  }
  return { pins, dropped }
}

/** How a scope is printed on a sheet item; null for all games. */
export function scopeLabel(lastN: LastN): string | null {
  return lastN ? `Last ${lastN} games` : null
}
