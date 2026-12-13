// What the floor plan draws for a finding, and the legend entries that explain it (SELF_REVIEW issue 40).
// FindingLayer and the legend both read these values, so a mark and its legend swatch cannot drift apart.
import type { Confidence, Layer } from '../api'
import { sideColor } from './bits'

export const MARK = {
  aim: 'var(--accent)',
  castOpacity: 0.55,
  ringDash: '5 4',
  clusterFill: 'var(--accent-soft)',
  clusterStroke: 'var(--accent)',
  plantFill: 'rgba(217,130,43,.16)',
  plantStroke: 'var(--atk)',
  centre: 'var(--ink)',
} as const

/** The side's colour, as FindingLayer draws casts, duels and rings (the app-wide side colour). */
export const sideMark = sideColor

/** The mean-aim line is drawn only for a fairly consistent aim (mean resultant length above 0.3). */
export const AIM_MIN_CONSISTENCY = 0.3
export const drawsAim = (consistency: number) => consistency > AIM_MIN_CONSISTENCY

/** A ring is solid only at the "high" frequency label: the 95% lower bound is at least 50%. */
export const ringDash = (c: Confidence) => (c === 'high' ? undefined : MARK.ringDash)

export type Swatch =
  | { kind: 'dot'; fill: string; stroke?: string; opacity?: number }
  | { kind: 'line'; stroke: string; dash?: string }
  | { kind: 'ring'; stroke: string; fill?: string; dash?: string }

export type LegendEntry = { label: string; swatch: Swatch } | { label: string; note: true }

const ringEntry = (stroke: string, c: Confidence): LegendEntry => {
  const dash = ringDash(c)
  return { label: dash ? 'Dashed ring: not in most rounds' : 'Solid ring: in most rounds, even at the low end of the interval',
           swatch: { kind: 'ring', stroke, dash } }
}

/** Legend entries for what FindingLayer draws for this layer (null: no finding selected). */
export function legendItems(layer: Layer | null, confidence: Confidence = 'insufficient'): LegendEntry[] {
  if (!layer) return [{ label: 'Pick a finding to draw it on the floor plan', note: true }]
  switch (layer.type) {
    case 'setup': {
      const s = layer.setup
      const c = sideMark(s.side)
      const out: LegendEntry[] = [{ label: s.side === 'attacker' ? 'Attack casts' : 'Defense casts', swatch: { kind: 'dot', fill: c, opacity: MARK.castOpacity } }]
      if (drawsAim(s.aim.consistency)) out.push({ label: 'Mean aim (sightline)', swatch: { kind: 'line', stroke: MARK.aim } })
      out.push(ringEntry(c, confidence))
      return out
    }
    case 'duel': {
      const c = sideMark(layer.duel.side)
      return [
        { label: 'Opening duel won', swatch: { kind: 'dot', fill: c, stroke: c } },
        { label: 'Opening duel lost', swatch: { kind: 'dot', fill: 'none', stroke: c } },
        ringEntry(c, confidence),
      ]
    }
    case 'operator_cluster':
      return [{ label: 'Where the Operator was held', swatch: { kind: 'ring', stroke: MARK.clusterStroke, fill: MARK.clusterFill } }]
    case 'plants':
      return [{ label: 'Plant site', swatch: { kind: 'ring', stroke: MARK.plantStroke, fill: MARK.plantFill } }]
    default:
      return [{ label: 'No map layer for this finding', note: true }]
  }
}
