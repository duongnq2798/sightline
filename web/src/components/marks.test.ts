// The floor-plan legend follows the layer (SELF_REVIEW issue 40). Layers are built by hand; no API call.
import { describe, expect, it } from 'vitest'
import type { Layer } from '../api'
import { MARK, legendItems, type LegendEntry } from './marks'

const labels = (items: LegendEntry[]) => items.map((i) => i.label)
const setup = (side: 'attacker' | 'defender', consistency: number): Layer => ({
  type: 'setup',
  setup: { id: 's', x: 0, y: 0, radius: 300, aim: { x: 1, y: 0, consistency }, ability: 'a', ability_name: 'A', class: 'smoke',
           points: [], side, position_is_device: false },
})
const duel: Layer = { type: 'duel', duel: { id: 'd', x: 0, y: 0, radius: 300, side: 'defender', points: [] } }

describe('legendItems', () => {
  it('setup: the finding side\'s casts, the aim line when drawn, and the ring', () => {
    expect(labels(legendItems(setup('attacker', 0.95), 'high'))).toEqual(
      ['Attack casts', 'Mean aim (sightline)', 'Solid ring: in most rounds, even at the low end of the interval'])
    const items = legendItems(setup('defender', 0.95), 'medium')
    expect(labels(items)).toEqual(['Defense casts', 'Mean aim (sightline)', 'Dashed ring: not in most rounds'])
    expect(items[0]).toEqual({ label: 'Defense casts', swatch: { kind: 'dot', fill: 'var(--def)', opacity: MARK.castOpacity } })
    expect(items[1]).toEqual({ label: 'Mean aim (sightline)', swatch: { kind: 'line', stroke: MARK.aim } })
  })

  it('setup: no aim entry when the aim line is not drawn (consistency 0.3 or less)', () => {
    expect(labels(legendItems(setup('attacker', 0.3), 'high'))).toEqual(
      ['Attack casts', 'Solid ring: in most rounds, even at the low end of the interval'])
  })

  it('the ring is solid only at the high label, and its swatch carries the same dash as the drawn ring', () => {
    const solid = legendItems(duel, 'high')[2]
    const dashed = legendItems(duel, 'low')[2]
    expect(solid).toEqual({ label: 'Solid ring: in most rounds, even at the low end of the interval', swatch: { kind: 'ring', stroke: 'var(--def)', dash: undefined } })
    expect(dashed).toEqual({ label: 'Dashed ring: not in most rounds', swatch: { kind: 'ring', stroke: 'var(--def)', dash: MARK.ringDash } })
  })

  it('duel: won filled and lost hollow in the side colour, then the ring', () => {
    const items = legendItems(duel, 'low')
    expect(labels(items)).toEqual(['Opening duel won', 'Opening duel lost', 'Dashed ring: not in most rounds'])
    expect(items[0]).toEqual({ label: 'Opening duel won', swatch: { kind: 'dot', fill: 'var(--def)', stroke: 'var(--def)' } })
    expect(items[1]).toEqual({ label: 'Opening duel lost', swatch: { kind: 'dot', fill: 'none', stroke: 'var(--def)' } })
  })

  it('operator_cluster: the soft disc', () => {
    const op: Layer = { type: 'operator_cluster', side: 'defender', bucket: 0, cluster: {} as never }
    expect(legendItems(op, 'low')).toEqual([{ label: 'Where the Operator was held', swatch: { kind: 'ring', stroke: MARK.clusterStroke, fill: MARK.clusterFill } }])
  })

  it('plants: the plant-site ring', () => {
    expect(legendItems({ type: 'plants', site: 'S1' }, 'medium')).toEqual([{ label: 'Plant site', swatch: { kind: 'ring', stroke: MARK.plantStroke, fill: MARK.plantFill } }])
  })

  it('operator: nothing is drawn, so one plain line', () => {
    expect(legendItems({ type: 'operator', side: 'attacker' }, 'high')).toEqual([{ label: 'No map layer for this finding', note: true }])
  })

  it('no finding selected: one plain line', () => {
    expect(legendItems(null)).toEqual([{ label: 'Pick a finding to draw it on the floor plan', note: true }])
  })
})

describe('the Operator forwardness layer (issue 52)', () => {
  const axis: Layer = { type: 'operator_axis', side: 'defender', median: 0.39, lo: 0.28, hi: 0.51, league_median: 0.25, rounds: 41, league_teams: 78 }
  it('names every mark it draws: the axis, the team median, its interval and the league median', () => {
    expect(labels(legendItems(axis))).toEqual([
      'Axis from the defense spawn (0%) to the attack spawn (100%)',
      'Team median position, one value per Operator round (41 rounds): 39%',
      '95% interval of that median: 28%–51%',
      'League median of 78 other teams\' medians: 25%',
    ])
  })
  it('never reads "No map layer" for a forwardness finding', () => {
    expect(labels(legendItems(axis)).join(' ')).not.toContain('No map layer')
  })
})
