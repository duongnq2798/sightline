// Synthetic findings for the frontend tests (made-up ids and counts; no GRID data).
import type { Finding } from './api'

export function finding(id: string, over: Partial<Finding> = {}): Finding {
  return {
    id, kind: 'operator_usage', class: 'operator', side: 'defender', title: `Finding ${id}`, statement: `Statement of ${id}.`,
    context: null, counter: 'Call it.', self_scout_note: null,
    rate: { k: 30, n: 41, p: 30 / 41, lo: 0.44, hi: 0.9, confidence: 'medium' }, baseline: null, lift: null, score: 0.4,
    layer: { type: 'operator', side: 'defender' }, rate_label: 'defense rounds', games: { k: 3, n: 4 },
    evidence: [], evidence_total: 0, player: null, ...over,
  }
}
