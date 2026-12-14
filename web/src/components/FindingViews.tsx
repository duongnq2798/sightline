import type { Finding, MapGeom, PerGame, RoundRef } from '../api'
import { clock, metres, pct, roundsShown, selfScoutLead, title } from '../format'
import { CardTitle, ConfGlyph, FindingChip, LeagueRows, PinIcon, RateBar, SideTag } from './bits'
import { MARK, alongAxis, drawsAim, legendItems, ringDash, sideMark, type Swatch } from './marks'
import { Sightline, type Project } from './MapView'

const KIND_LABEL: Record<Finding['kind'], string> = {
  utility_setup: 'Utility', operator_usage: 'Operator', operator_position: 'Operator', operator_forwardness: 'Operator', attack_site: 'Attack', opening_duel: 'Duel',
}

export function FindingCard({ f, active, pinned, onSelect, onPin }: {
  f: Finding; active: boolean; pinned: boolean; onSelect: () => void; onPin: () => void
}) {
  // A setup card's two league circles (issue 44); other findings have one league and read as before.
  const circles = f.layer.type === 'setup' ? { radius: f.layer.setup.radius, area: f.area_baseline } : null
  return (
    <div style={{ position: 'relative' }}>
      <button className="finding" aria-current={active} onClick={onSelect}>
        <span className="kicker">
          <SideTag side={f.side} />
          <span>{KIND_LABEL[f.kind]}{f.class && f.kind === 'utility_setup' ? ` · ${f.class}` : ''}</span>
          <ConfGlyph c={f.rate.confidence} />
        </span>
        <CardTitle title={f.title} r={f.rate} />
        {/* Hidden on the card (issue 45): the full sentence stays in the DOM, so it is part of the button's accessible
            name, and the Finding panel prints it in full beside the selected card. */}
        <p className="stmt">{f.statement}</p>
        <span className="meta-row">
          <RateBar r={f.rate} baseline={f.baseline} label={f.title} counts={f.rate_label} short={f.rate_label_short} circles={circles} variant="card" />
        </span>
        <span className="foot-row"><FindingChip f={f} /></span>
      </button>
      <button className="pin" aria-pressed={pinned} onClick={onPin} aria-label={pinned ? `Remove “${f.title}” from the match sheet` : `Pin “${f.title}” to the match sheet`} title={pinned ? 'Pinned to the match sheet' : 'Pin to the match sheet'}>
        <PinIcon filled={pinned} />
      </button>
    </div>
  )
}

/** Draws a finding's evidence on the map. Everything drawn comes from the finding's own data. */
export function FindingLayer({ f, p, cell, geom }: { f: Finding; p: Project; cell: number; geom: MapGeom }) {
  const L = f.layer
  if (L.type === 'setup') {
    const s = L.setup
    const color = sideMark(s.side)
    const [cx, cy] = p(s.x, s.y)
    return (
      <g>
        {s.points.map((pt, i) => {
          const [x, y] = p(pt.x, pt.y)
          return <circle key={i} cx={x} cy={y} r={1.6} fill={color} opacity={MARK.castOpacity} />
        })}
        <circle cx={cx} cy={cy} r={Math.max(s.radius / cell, 3)} fill="none" stroke={color} strokeWidth={2}
          strokeDasharray={ringDash(f.rate.confidence)} vectorEffect="non-scaling-stroke" />
        {drawsAim(s.aim.consistency) && (
          <Sightline p={p} wx={s.x} wy={s.y} dx={s.aim.x} dy={s.aim.y} lengthCm={s.position_is_device ? 600 : 1600} color={MARK.aim}
            confidence={s.aim.consistency > 0.85 ? 'high' : s.aim.consistency > 0.6 ? 'medium' : 'low'} width={2.5} />
        )}
        <circle cx={cx} cy={cy} r={3.2} fill={MARK.centre} stroke="var(--surface)" strokeWidth={2} vectorEffect="non-scaling-stroke" />
      </g>
    )
  }
  if (L.type === 'operator_cluster') {
    const c = L.cluster
    const [cx, cy] = p(c.x, c.y)
    return (
      <g>
        <circle cx={cx} cy={cy} r={Math.max(c.radius / cell, 4)} fill={MARK.clusterFill} stroke={MARK.clusterStroke} strokeWidth={2} vectorEffect="non-scaling-stroke" />
        <circle cx={cx} cy={cy} r={3.2} fill={MARK.centre} />
      </g>
    )
  }
  if (L.type === 'duel') {
    const d = L.duel
    const color = sideMark(d.side)
    const [cx, cy] = p(d.x, d.y)
    return (
      <g>
        {d.points.map((pt, i) => {
          const [x, y] = p(pt.x, pt.y)
          // Won duels filled, lost duels hollow: shape as well as colour.
          return <circle key={i} cx={x} cy={y} r={2.4} fill={pt.won ? color : 'none'} stroke={color} strokeWidth={1.2} vectorEffect="non-scaling-stroke" />
        })}
        <circle cx={cx} cy={cy} r={Math.max(d.radius / cell, 4)} fill="none" stroke={color} strokeWidth={2}
          strokeDasharray={ringDash(f.rate.confidence)} vectorEffect="non-scaling-stroke" />
        <circle cx={cx} cy={cy} r={3.2} fill={MARK.centre} stroke="var(--surface)" strokeWidth={2} vectorEffect="non-scaling-stroke" />
      </g>
    )
  }
  if (L.type === 'operator_axis') {
    const own = geom.spawns[L.side], enemy = geom.spawns[L.side === 'attacker' ? 'defender' : 'attacker']
    if (!own || !enemy) return null
    const color = sideMark(L.side)
    const at = (v: number) => { const q = alongAxis(own, enemy, v); return p(q.x, q.y) }
    const [ax, ay] = at(0), [bx, by] = at(1), [lx, ly] = at(L.lo), [hx, hy] = at(L.hi), [mx, my] = at(L.median), [gx, gy] = at(L.league_median)
    return (
      <g>
        <line x1={ax} y1={ay} x2={bx} y2={by} stroke={MARK.axis} strokeWidth={1.5} strokeDasharray={MARK.axisDash} vectorEffect="non-scaling-stroke" />
        <line x1={lx} y1={ly} x2={hx} y2={hy} stroke={color} strokeWidth={6} strokeLinecap="round" vectorEffect="non-scaling-stroke" />
        <circle cx={gx} cy={gy} r={6} fill="none" stroke={MARK.centre} strokeWidth={2} vectorEffect="non-scaling-stroke" />
        <circle cx={mx} cy={my} r={4.5} fill={color} stroke="var(--surface)" strokeWidth={1.5} vectorEffect="non-scaling-stroke" />
      </g>
    )
  }
  if (L.type === 'plants') {
    const s = geom.sites.find((q) => q.id === L.site)
    if (!s) return null
    const [cx, cy] = p(s.x, s.y)
    return <circle cx={cx} cy={cy} r={Math.max(s.radius / cell, 6)} fill={MARK.plantFill} stroke={MARK.plantStroke} strokeWidth={2.5} vectorEffect="non-scaling-stroke" />
  }
  return null
}

/** One legend swatch, drawn with the same values FindingLayer uses for the mark. */
function LegendSwatch({ s }: { s: Swatch }) {
  return (
    <svg width="22" height="12" viewBox="0 0 22 12" aria-hidden="true">
      {s.kind === 'dot' && <circle cx="11" cy="6" r="3.6" fill={s.fill} stroke={s.stroke} strokeWidth={s.stroke ? 1.4 : 0} opacity={s.opacity} />}
      {s.kind === 'line' && <line x1="1" y1="6" x2="21" y2="6" stroke={s.stroke} strokeWidth="2.5" strokeDasharray={s.dash} />}
      {s.kind === 'ring' && <circle cx="11" cy="6" r="5" fill={s.fill ?? 'none'} stroke={s.stroke} strokeWidth="1.8" strokeDasharray={s.dash} />}
    </svg>
  )
}

/** The floor-plan legend for what is drawn: the selected finding's layer, or a plain line when nothing is. */
export function MapLegend({ f }: { f: Finding | null }) {
  const items = legendItems(f ? f.layer : null, f?.rate.confidence)
  return (
    <div className="map-legend">
      {items.map((it) => 'note' in it
        ? <span key={it.label} className="muted">{it.label}</span>
        : <span key={it.label}><LegendSwatch s={it.swatch} /> {it.label}</span>)}
    </div>
  )
}

export function EvidencePanel({ f, onRound, selfScout }: { f: Finding; onRound: (r: RoundRef) => void; selfScout: boolean }) {
  const s = f.layer.type === 'setup' ? f.layer.setup : null
  return (
    <div>
      <div className="panel">
        <h4>Finding</h4>
        <p className="statement">{f.statement}</p>
        {f.context && <p className="muted" style={{ fontSize: 13, margin: '8px 0 0' }}>{f.context}</p>}
        {!selfScout && f.counter && (
          <div className="counter"><b>Suggested counter</b>{f.counter}<div className="ledger muted" style={{ fontSize: 11, marginTop: 6 }}>Rule-based suggestion. Validate in scrims.</div></div>
        )}
        {selfScout && f.self_scout_note && <div className="counter"><b>{f.self_scout_kind ? `Self-scout · ${selfScoutLead(f.self_scout_kind)}` : 'Self-scout'}</b>{f.self_scout_note}</div>}
      </div>
      <div className="panel">
        <h4>Evidence</h4>
        <dl className="kv">
          <dt>Observed</dt><dd>{f.rate.k} of {f.rate.n} {f.rate_label}</dd>
          {f.games && <><dt>Games</dt><dd>seen in {f.games.k} of the {f.games.n} games behind the {f.rate.n} rounds</dd></>}
          {f.per_game && f.per_game.length > 0 && <><dt>By game</dt><dd><PerGameRow games={f.per_game} /></dd></>}
          <dt>Rate</dt><dd>{pct(f.rate.p)} (95% CI {pct(f.rate.lo)}–{pct(f.rate.hi)}){f.rate.deff !== undefined && <span className="muted"> · the interval allows for rounds of the same game being alike</span>}</dd>
          <dt>How often, at worst</dt><dd><ConfGlyph c={f.rate.confidence} /></dd>
          {f.league_difference && <><dt>Against league</dt><dd>{signedPoints(f.league_difference.diff)} points (95% CI {signedPoints(f.league_difference.lo)} to {signedPoints(f.league_difference.hi)}) · {f.league_difference.direction === 'same' ? 'about as often: the interval includes zero' : `${f.league_difference.direction} often than other teams`}</dd></>}
          {f.difference && <><dt>Above league</dt><dd>{signedPoints(f.difference.diff)} points (95% CI {signedPoints(f.difference.lo)} to {signedPoints(f.difference.hi)}, corrected for {f.difference.tests} areas)</dd></>}
          {f.won && <><dt>Duels won</dt><dd>{f.won.k} of {f.won.n} ({pct(f.won.p)}, 95% CI {pct(f.won.lo)}–{pct(f.won.hi)}) · filled dots won, hollow lost</dd></>}
          {s ? <LeagueRows baseline={f.baseline} radius={s.radius} area={f.area_baseline} />
            : f.baseline && f.baseline.n > 0 && <><dt>League</dt><dd>{pct(f.baseline.p)} ({f.baseline.k}/{f.baseline.n})</dd></>}
          {s && <><dt>Ability</dt><dd>{s.ability_name} · {title(f.agent)}</dd></>}
          {s && <><dt>Aim spread</dt><dd>R = {s.aim.consistency.toFixed(2)} {s.aim.consistency > 0.9 ? '(fixed lineup)' : ''}</dd></>}
          {s && <><dt>Spot</dt><dd>{s.position_is_device ? 'device position (placed at caster)' : 'throw spot; landing not in data'}</dd></>}
          {s && s.points.length > 0 && <><dt>Typical time</dt><dd>{clock([...s.points].map((q) => q.t ?? 0).sort((a, b) => a - b)[Math.floor(s.points.length / 2)])}</dd></>}
          {f.player && <><dt>Player</dt><dd>{f.player}</dd></>}
        </dl>
      </div>
      <div className="panel">
        <h4>Rounds behind this finding ({roundsShown(f.evidence.length, f.evidence_total)}). Open one to replay it.</h4>
        {f.evidence.length === 0 ? <p className="muted" style={{ margin: 0, fontSize: 13 }}>No rounds listed for this finding.</p> : (
          <ul className="rounds">
            {f.evidence.map((r) => (
              <li key={`${r.game_id}:${r.round_no}`}>
                <button onClick={() => onRound(r)}>
                  <span>{r.date}</span>
                  <span>vs {r.opponent} · R{r.round_no}</span>
                  <span className={r.won ? 'won' : 'lost'}>{r.won ? 'WON' : 'LOST'}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

const signedPoints = (v: number) => { const n = Math.floor(v * 1000 + 0.5) / 10; return n > 0 ? `+${n.toFixed(1)}` : n < 0 ? `−${(-n).toFixed(1)}` : '0.0' }

/** The rate game by game, newest first: each game's rounds with the habit over its rounds behind the rate. */
export function PerGameRow({ games }: { games: PerGame[] }) {
  return (
    <ul className="per-game" aria-label="Rounds with this setup in each game, newest first">
      {games.map((g) => {
        const who = `${g.date ?? 'undated'}${g.opponent ? ` vs ${g.opponent}` : ''}: ${g.k} of ${g.n} rounds`
        return <li key={g.game_id} className={g.k === 0 ? 'none' : undefined} title={who} aria-label={who}>{g.k}/{g.n}</li>
      })}
    </ul>
  )
}

export function distanceLabel(cm: number | null) { return metres(cm) }
