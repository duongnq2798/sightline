import React from 'react'
import { AbsoluteFill, Easing, Img, interpolate, Sequence, staticFile, useVideoConfig } from 'remotion'
import { Audio } from '@remotion/media'
import { AppFrame, Backdrop, Captions, Chapter, FW, useT, Wordmark } from './components'
import { boxOf, center, extraBox, replayFrames, sheetPrint, shotFile, union, wordAt, type Box } from './lib'
import { c, ease, fonts } from './theme'
import timeline from './timeline.json'

const ez = Easing.bezier(...ease)
const fade = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ez })
const L = timeline.lead
const S = (id: string) => shotFile(id)

// ---------------------------------------------------------------- shared bits
const Kicker: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = c.accent }) => (
  <div style={{ fontFamily: fonts.ledger, fontSize: 30, letterSpacing: '0.14em', textTransform: 'uppercase', color }}>{children}</div>
)
const Big: React.FC<{ children: React.ReactNode; size?: number }> = ({ children, size = 150 }) => (
  <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: size, lineHeight: 0.95, letterSpacing: '0.01em', textTransform: 'uppercase', color: c.ink }}>{children}</div>
)
const Rise: React.FC<{ at: number; until?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, until, children, style }) => {
  const t = useT()
  const o = fade(t, at, at + 0.6) * (until === undefined ? 1 : 1 - fade(t, until, until + 0.45))
  return <div style={{ opacity: o, translate: `0 ${(1 - fade(t, at, at + 0.7)) * 28}px`, ...style }}>{o > 0 ? children : null}</div>
}
const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: 'rgba(17,17,19,.96)', border: `1px solid ${c.line}`, borderRadius: 18, boxShadow: '0 40px 120px rgba(0,0,0,.6)', ...style }}>{children}</div>
)
const Stat: React.FC<{ value: string; label: string; accent?: boolean }> = ({ value, label, accent }) => (
  <div>
    <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 88, lineHeight: 1, color: accent ? c.accent : c.ink }}>{value}</div>
    <div style={{ fontFamily: fonts.ui, fontSize: 30, color: c.muted, marginTop: 8 }}>{label}</div>
  </div>
)

// ---------------------------------------------------------------- 1. hook
const Hook: React.FC = () => {
  const t = useT()
  const nights = ['MON', 'TUE', 'WED']
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: 0.16 * (1 - fade(t, 8.6, 9.6)) + 0.9 * fade(t, 9.1, 11.6), filter: `blur(${interpolate(t, [9.1, 11.6], [14, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}px)`, scale: String(1.18 - 0.1 * fade(t, 9.1, 11.8)) }}>
        <Img src={staticFile(S('nrg_lotus'))} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `linear-gradient(90deg, ${c.bg} 0%, rgba(9,9,11,.82) 55%, rgba(9,9,11,.35) 100%)`, opacity: 1 - 0.55 * fade(t, 10.2, 11.8) }} />
      <AbsoluteFill style={{ padding: '0 150px', justifyContent: 'center', gap: 34 }}>
        <Rise at={0.15} until={8.7}><Kicker>Monday · 21:00</Kicker></Rise>
        <Rise at={1.5} until={8.7}><Big>Thursday:<br />your team plays <span style={{ color: c.accent }}>NRG</span>.</Big></Rise>
        <Rise at={4.4} until={8.7} style={{ display: 'flex', flexDirection: 'column', gap: 18, width: 1080, marginTop: 20 }}>
          {nights.map((n, i) => {
            const p = fade(t, 4.6 + i * 0.5, 8.4 + i * 0.1)
            return (
              <div key={n} style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
                <div style={{ width: 80, fontFamily: fonts.ledger, fontSize: 26, color: c.muted }}>{n}</div>
                <div style={{ flex: 1, height: 22, borderRadius: 6, background: c.surface2, border: `1px solid ${c.line}`, position: 'relative', overflow: 'hidden' }}>
                  {Array.from({ length: 34 }).map((_, j) => (
                    <div key={j} style={{ position: 'absolute', left: `${j * 3 + 0.6}%`, top: 5, width: '1.6%', height: 10, borderRadius: 2, background: 'rgba(255,255,255,.08)' }} />
                  ))}
                  <div style={{ position: 'absolute', left: `${p * 100}%`, top: -4, width: 3, height: 30, background: c.atk }} />
                </div>
                <div style={{ width: 160, fontFamily: fonts.ledger, fontSize: 24, color: c.muted }}>VOD {String(Math.floor(p * 100)).padStart(2, '0')}%</div>
              </div>
            )
          })}
        </Rise>
        <div style={{ position: 'absolute', left: 150, top: 430 }}>
          <Rise at={9.0}><Big size={190}>Or ask<br /><span style={{ color: c.accent }}>the data.</span></Big></Rise>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  )
}

// ---------------------------------------------------------------- 2. intro
const Counter: React.FC<{ to: number; at: number }> = ({ to, at }) => {
  const t = useT()
  const v = Math.round(to * fade(t, at, at + 1.6))
  return <>{v.toLocaleString('en-US')}</>
}
const Intro: React.FC = () => {
  const t = useT()
  const ray = fade(t, 0.2, 1.1)
  const wSeries = wordAt('intro', '817'), wRounds = wordAt('intro', '40')
  // The title holds until the voice moves on ("and counts what a team does"), then the app comes in.
  const tOut = wordAt('intro', 'and', 1) - 0.3
  const titleOut = fade(t, tOut, tOut + 0.6)
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 70, opacity: 1 - titleOut, scale: String(1 - 0.04 * titleOut) }}>
        <Rise at={0}><Wordmark size={150} ray={ray} /></Rise>
        <Rise at={0.9}><div style={{ fontFamily: fonts.ui, fontSize: 40, color: c.ink2 }}>Opponent tendencies from official GRID match data</div></Rise>
        <div style={{ display: 'flex', gap: 140, marginTop: 10 }}>
          <Rise at={wSeries}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 130, color: c.ink, lineHeight: 1 }}><Counter to={817} at={wSeries} /></div>
              <Kicker color={c.muted}>official series</Kicker>
            </div>
          </Rise>
          <Rise at={wRounds}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 130, color: c.accent, lineHeight: 1 }}><Counter to={40595} at={wRounds} /></div>
              <Kicker color={c.muted}>rounds counted</Kicker>
            </div>
          </Rise>
        </div>
      </AbsoluteFill>
      <Sequence from={Math.round((tOut + 0.2) * 30)} layout="none">
        <IntroApp o={Math.round((tOut + 0.2) * 30) / 30} />
      </Sequence>
    </AbsoluteFill>
  )
}
const IntroApp: React.FC<{ o: number }> = ({ o }) => {
  // Starts o seconds into the intro scene; chips and the limits panel follow the words.
  const wNo = wordAt('intro', 'no'), wEvery = wordAt('intro', 'every', 0), wRate = wordAt('intro', 'every', 1)
  const chips = [
    { at: wNo - o, text: 'No AI guesswork' },
    { at: wEvery - o, text: 'Every sentence: counted rounds' },
    { at: wRate - o, text: 'Every habit: a 95% interval' },
  ]
  return (
    <AppFrame
      layers={[{ src: S('nrg_lotus'), at: 0 }, { src: S('limits'), at: wEvery - 0.2 - o }]}
      cam={[{ at: 0, zoom: 1 }, { at: 1.2, box: [0, 0, 760, 330], pad: 0, dur: 1.4 }, { at: wEvery - 0.2 - o, box: [420, 59, 720, 783], pad: 20, dur: 1.2 }]}
      spots={[{ box: [18, 6, 624, 14], from: 2.2, to: 4.2, spotlight: false }]}
    >
      <div style={{ position: 'absolute', right: 24, top: 150, display: 'flex', flexDirection: 'column', gap: 18, alignItems: 'flex-end' }}>
        {chips.map((ch) => (
          <Rise key={ch.text} at={ch.at} until={9.9}>
            <div style={{ padding: '12px 20px', borderRadius: 12, background: c.accent, color: c.accentInk, fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 36, textTransform: 'uppercase', letterSpacing: '0.03em', boxShadow: '0 20px 60px rgba(0,0,0,.5)' }}>{ch.text}</div>
          </Rise>
        ))}
      </div>
    </AppFrame>
  )
}

// ---------------------------------------------------------------- 3. NRG on Haven
const Bars: React.FC<{ at: number; until: number }> = ({ at, until }) => {
  const t = useT()
  const o = fade(t, at, at + 0.5) * (1 - fade(t, until, until + 0.4))
  if (o <= 0) return null
  const p = fade(t, at + 0.3, at + 1.6)
  const q = fade(t, at + 1.7, at + 2.6)
  const r = fade(t, at + 3.0, at + 3.9)
  const row = (label: string, sub: string, pct: number, color: string, prog: number) => (
    <div style={{ marginBottom: 46 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 14 }}>
        <div style={{ fontFamily: fonts.ui, fontSize: 34, color: c.ink, fontWeight: 600 }}>{label}</div>
        <div style={{ fontFamily: fonts.ledger, fontSize: 30, color: c.muted }}>{sub}</div>
      </div>
      <div style={{ height: 44, borderRadius: 10, background: c.surface2, border: `1px solid ${c.line}`, overflow: 'hidden' }}>
        <div style={{ width: `${pct * prog}%`, minWidth: prog > 0 ? 8 : 0, height: '100%', background: color, borderRadius: 10 }} />
      </div>
      <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 64, color, marginTop: 8 }}>{(pct * prog).toFixed(pct < 10 ? 1 : 0)}%</div>
    </div>
  )
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', opacity: o }}>
      <Card style={{ width: 1260, padding: '50px 60px 20px', scale: String(0.96 + 0.04 * o) }}>
        <Kicker>Toxic Screen from the same spot · Haven defense</Kicker>
        <div style={{ height: 34 }} />
        {row("s0m (NRG)", '30 of 41 rounds · 95% CI 44–90%', 73.2, c.accent, p)}
        {row("Other teams, within 2.6 m", '66 of 1,458 · 95% CI 3.6–5.7%', 4.5, c.lineStrong, q)}
        {row("Other teams, within 8 m", '176 of 1,458 · 95% CI 10.5–13.8%', 12.1, c.lineStrong, r)}
      </Card>
    </AbsoluteFill>
  )
}
const Haven: React.FC = () => {
  const t = useT()
  const top = boxOf('haven', 'topCard')
  const stmt = boxOf('haven', 'statement')
  const summary = boxOf('haven', 'summary')
  const chip = boxOf('haven', 'chip')
  const wTop = wordAt('haven', 'top'), w30 = wordAt('haven', '30'), wOther = wordAt('haven', 'other'), wGap = wordAt('haven', 'gap')
  const wHeads = wordAt('haven', 'heads'), wEnd = wordAt('haven', 'league', 0, 'e')
  const barsUntil = wGap + 0.6
  const dimBars = 0.72 * fade(t, wOther - 0.1, wOther + 0.4) * (1 - fade(t, barsUntil, barsUntil + 0.4))
  return (
    <AppFrame
      layers={[{ src: S('nrg_lotus'), at: 0 }, { src: S('haven'), at: L + 1.5 }]}
      cam={[{ at: 0, zoom: 1 }, { at: wTop - 0.5, box: union(top, boxOf('haven', 'map')), pad: 20, dur: 1.2 }, { at: w30 - 0.5, box: stmt, pad: 30, dur: 1.1 }, { at: wOther - 0.6, zoom: 1, dur: 0.9 }, { at: wHeads - 0.5, box: union(summary, stmt), pad: 30, dur: 1.1 }]}
      cursor={[{ at: 0.2, x: 860, y: 420 }, { at: 0.5, ...center(chip), click: true, dur: 0.85 }, { at: 2.4, x: 300, y: 430, dur: 1.2 }]}
      spots={[
        { box: top, from: wTop, to: w30 - 0.6, label: 'Ranked first' },
        { box: stmt, from: w30 + 0.3, to: wOther - 0.7, spotlight: false, label: '30/41 · 3 of 4 games' },
        { box: summary, from: wHeads + 0.4, to: wEnd + 0.4, spotlight: false },
      ]}
      dim={dimBars}
    >
      <Chapter kicker="Use case 1 · Monday, 21:00" title="Match prep vs NRG" at={0.1} until={L + 5.0} />
      <Bars at={wOther - 0.1} until={barsUntil} />
    </AppFrame>
  )
}

// ---------------------------------------------------------------- 4. evidence and replay
const Evidence: React.FC = () => {
  const t = useT()
  const first = boxOf('haven_rounds', 'firstRound')
  const startReplay = L + 2.5
  const idx = Math.round(interpolate(t, [startReplay, L + 7.4, L + 10.2], [0, 21, 38], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))
  const replay = t >= startReplay ? [{ src: replayFrames[idx], at: startReplay }] : []
  return (
    <AppFrame
      layers={[{ src: S('haven_rounds'), at: 0 }, ...replay]}
      enter={false}
      cam={[{ at: 0, box: [1100, Math.max(0, first[1] - 30), 330, 420], dur: 0.9 }, { at: startReplay, box: boxOf('replay_00', 'dialog'), pad: 10, dur: 0.8 }, { at: L + 6.6, box: [250, 200, 300, 240], dur: 1.2 }]}
      cursor={[{ at: 0.3, x: 1200, y: 700 }, { at: L + 1.2, ...center(first), click: true, dur: 0.8 }]}
      spots={[{ box: first, from: L + 1.0, to: L + 2.4, spotlight: false }]}
      cursorHide={L + 2.5}
    />
  )
}

// ---------------------------------------------------------------- 5. honesty, counter, pin
const Honest: React.FC = () => {
  const ctx = boxOf('haven_counter', 'context')
  const counter = boxOf('haven_counter', 'counter')
  const pin = boxOf('haven_counter', 'pin')
  return (
    <AppFrame
      layers={[{ src: S('haven_counter'), at: 0 }, { src: S('haven_pinned'), at: L + 16.3 }]}
      enter={false}
      cam={[{ at: 0, zoom: 1 }, { at: 0.4, box: union(boxOf('haven', 'statement'), ctx), pad: 24, dur: 1.2 }, { at: L + 12.4, box: counter, pad: 30, dur: 0.9 }, { at: L + 15.2, box: [180, 270, 420, 300], dur: 1.0 }]}
      cursor={[{ at: L + 14.8, x: 600, y: 520 }, { at: L + 15.4, ...center(pin), click: true, dur: 0.8 }]}
      spots={[
        { box: ctx, from: L + 3.0, to: L + 12.0, label: 'Correlation, not proof' },
        { box: counter, from: L + 13.0, to: L + 15.0, spotlight: false, label: 'Rule-based counter' },
      ]}
    />
  )
}

// ---------------------------------------------------------------- 6. Operator on Ascent
const Operator: React.FC = () => {
  const chip = extraBox('ascentChip')
  const wOn = wordAt('operator', 'ascent'), wFur = wordAt('operator', 'further'), wCtr = wordAt('operator', 'counter'), wEnd = wordAt('operator', 'contact', 0, 'e')
  return (
    <AppFrame
      layers={[{ src: S('haven_pinned'), at: 0 }, { src: S('ascent_op'), at: 1.9 }]}
      enter={false}
      cam={[{ at: 0, zoom: 1 }, { at: wOn + 0.4, box: union(boxOf('ascent_op', 'card'), boxOf('ascent_op', 'statement')), pad: 10, dur: 1.2 }, { at: wCtr - 0.5, box: boxOf('ascent_op', 'counter'), pad: 40, dur: 1.0 }]}
      cursor={[{ at: 0.2, x: 700, y: 400 }, { at: 0.6, ...center(chip), click: true, dur: 1.1 }]}
      spots={[
        { box: boxOf('ascent_op', 'statement'), from: wFur - 0.2, to: wCtr - 0.6, spotlight: false, label: 'Further forward than 97% of 78 other teams' },
        { box: boxOf('ascent_op', 'counter'), from: wCtr + 0.3, to: wEnd + 0.4, spotlight: false, label: 'Counter' },
      ]}
    >
      <Chapter kicker="Operator profile · NRG on Ascent" title="Where their Operator plays" at={0.3} until={wOn + 1.2} />
    </AppFrame>
  )
}

// ---------------------------------------------------------------- 7. self-scout
const SelfScout: React.FC = () => {
  const pickerBtn = boxOf('c9_lotus', 'picker')
  const c9 = boxOf('picker', 'cloud9')
  const wPick = wordAt('selfscout', 'pick'), wLotus = wordAt('selfscout', 'lotus'), wTell = wordAt('selfscout', "that's"), wEnd = wordAt('selfscout', 'first', 0, 'e')
  return (
    <AppFrame
      layers={[{ src: S('ascent_pinned'), at: 0 }, { src: S('picker'), at: wPick - 0.3 }, { src: S('c9_lotus'), at: wPick + 1.0 }, { src: S('c9_note'), at: wTell - 0.5 }]}
      enter={false}
      cam={[{ at: 0, zoom: 1 }, { at: wLotus - 0.4, box: union(boxOf('c9_lotus', 'card'), boxOf('c9_lotus', 'map')), pad: 16, dur: 1.2 }, { at: wTell - 0.5, box: boxOf('c9_note', 'note'), pad: 34, dur: 1.0 }]}
      cursor={[{ at: 0.1, x: 760, y: 360 }, { at: wPick - 1.0, ...center(pickerBtn), click: true, dur: 0.7 }, { at: wPick, ...center(c9), click: true, dur: 0.75 }, { at: wPick + 1.6, x: 300, y: 600, dur: 1 }]}
      spots={[
        { box: boxOf('c9_lotus', 'card'), from: wLotus + 0.6, to: wTell - 0.6, label: "Cloud9's tell" },
        { box: boxOf('c9_note', 'note'), from: wTell + 0.2, to: wEnd + 0.4, spotlight: false, label: 'Self-scout' },
      ]}
    >
      <Chapter kicker="Use case 2 · Scrim block" title="Self-scout Cloud9" at={0.2} until={wLotus - 0.4} />
    </AppFrame>
  )
}

// ---------------------------------------------------------------- 8. match day
// The printed sheet: first the whole page, then closer on the calls and the evidence under each one.
const PAPER_W = 1240
const Paper: React.FC<{ at: number; zoomAt: number }> = ({ at, zoomAt }) => {
  const t = useT()
  const o = fade(t, at, at + 0.6)
  if (o <= 0) return null
  const z = interpolate(t, [zoomAt, zoomAt + 1.1], [0.5, 0.84], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.45, 0, 0.2, 1) })
  return (
    <AbsoluteFill style={{ background: `rgba(9,9,11,${0.72 * o})` }}>
      <Img src={staticFile(sheetPrint)} style={{
        position: 'absolute', left: (1920 - PAPER_W) / 2, top: 26, width: PAPER_W, height: PAPER_W * 1.4142, transformOrigin: '50% 0', scale: String(z),
        opacity: o, translate: `0 ${(1 - o) * 60}px`, borderRadius: 4, background: '#fff', boxShadow: '0 40px 120px rgba(0,0,0,.7)',
      }} />
    </AbsoluteFill>
  )
}
const MatchDay: React.FC = () => {
  const l10 = extraBox('last10')
  const print = boxOf('matchsheet', 'print')
  const wPage = wordAt('matchday', 'one'), wEach = wordAt('matchday', 'each')
  return (
    <AppFrame
      layers={[{ src: S('c9_lotus'), at: 0 }, { src: S('c9_last10'), at: L + 2.2 }, { src: S('matchsheet'), at: L + 5.6 }]}
      enter={false}
      cam={[{ at: 0, zoom: 1 }, { at: 0.4, box: [640, 0, 800, 200], pad: 0, dur: 1.1 }, { at: L + 5.6, zoom: 1, dur: 0.8 }, { at: L + 6.4, box: [140, 150, 1180, 560], pad: 10, dur: 0.9 }]}
      cursor={[{ at: 0.2, x: 1000, y: 300 }, { at: 0.8, ...center(l10), click: true, dur: 0.9 }, { at: L + 6.7, ...center(print), click: true, dur: 0.9 }]}
      spots={[
        { box: [658, 5, 238, 15], from: L + 2.6, to: L + 5.2, spotlight: false, label: 'Last 10 games' },
      ]}
    >
      <Chapter kicker="Use case 3 · Match day" title="One page for the players" at={L + 5.7} until={L + 7.5} />
      <Paper at={wPage - 0.5} zoomAt={wEach - 0.7} />
    </AppFrame>
  )
}

// ---------------------------------------------------------------- 9. any team
const Typed: React.FC<{ text: string; at: number; cps?: number }> = ({ text, at, cps = 34 }) => {
  const t = useT()
  const n = Math.max(0, Math.min(text.length, Math.floor((t - at) * cps)))
  return <>{text.slice(0, n)}{t >= at && n < text.length ? <span style={{ color: c.accent }}>▌</span> : null}</>
}
const AnyTeam: React.FC = () => {
  const badges = ['Runs on your machine', 'No trackers, no cookies', 'GRID data never leaves it']
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <Chapter kicker="Use case 4 · After the hackathon" title="Any team, its own GRID files" at={0.1} />
      <Rise at={0.4} style={{ marginTop: 40 }}>
        <Card style={{ width: 1480, padding: 0, overflow: 'hidden' }}>
          <div style={{ display: 'flex', gap: 10, padding: '18px 22px', borderBottom: `1px solid ${c.line}`, background: c.surface2 }}>
            {[0, 1, 2].map((i) => <div key={i} style={{ width: 14, height: 14, borderRadius: 99, background: c.line }} />)}
            <div style={{ marginLeft: 16, fontFamily: fonts.ledger, fontSize: 22, color: c.muted }}>terminal</div>
          </div>
          <div style={{ padding: '40px 48px', fontFamily: fonts.ledger, fontSize: 44, lineHeight: 1.65, color: c.ink }}>
            <div><span style={{ color: c.muted }}>$ </span><Typed text="python -m sightline build --feeds ./our-grid-files" at={L + 2.9} /></div>
            <div style={{ color: c.muted, fontSize: 28 }}>{useT() > L + 5.3 ? '  Built .cache/sightline.sqlite from your series' : ''}</div>
            <div><span style={{ color: c.muted }}>{useT() > L + 5.6 ? '$ ' : ''}</span><Typed text="python -m sightline serve" at={L + 5.7} /></div>
            <div style={{ color: c.accent, fontSize: 28 }}>{useT() > L + 6.6 ? '  → http://127.0.0.1:8765' : ''}</div>
          </div>
        </Card>
      </Rise>
      <div style={{ display: 'flex', gap: 22, marginTop: 44 }}>
        {badges.map((b, i) => (
          <Rise key={b} at={L + 6.6 + i * 0.6}>
            <div style={{ padding: '14px 24px', borderRadius: 12, border: `1px solid ${c.accentMid}`, background: c.accentSoft, color: c.ink, fontFamily: fonts.ui, fontSize: 36, fontWeight: 500 }}>{b}</div>
          </Rise>
        ))}
      </div>
    </AbsoluteFill>
  )
}

// ---------------------------------------------------------------- 10. JetBrains
// Each screenshot is cropped to the part that reads at 1080p: [x, y, w, h] in source pixels.
const SHOTS = {
  tests: { src: 'captures/jb_tests.jpg', w: 1512, crop: [988, 34, 446, 404], label: 'PyCharm coverage, first run (12 Dec)' },
  air1: { src: 'captures/jb_air1.png', w: 1621, crop: [90, 45, 830, 565], label: 'JetBrains Air: issues 3, 4 and 5' },
  air2: { src: 'captures/jb_air2.png', w: 1513, crop: [0, 45, 805, 640], label: 'JetBrains Air: tests for the analysis' },
} as const
const Shot: React.FC<{ shot: keyof typeof SHOTS; at: number; x: number; y: number; w: number }> = ({ shot, at, x, y, w }) => {
  const t = useT()
  const o = fade(t, at, at + 0.7)
  const { src, w: natW, crop, label } = SHOTS[shot]
  const k = w / crop[2]
  return (
    <div style={{ position: 'absolute', left: x, top: y + (1 - o) * 40, width: w, opacity: o }}>
      <div style={{ position: 'relative', height: crop[3] * k, borderRadius: 14, overflow: 'hidden', border: `1px solid ${c.line}`, boxShadow: '0 40px 100px rgba(0,0,0,.65)', background: c.surface }}>
        <Img src={staticFile(src)} style={{ position: 'absolute', left: -crop[0] * k, top: -crop[1] * k, width: natW * k, maxWidth: 'none' }} />
      </div>
      <div style={{ marginTop: 12, fontFamily: fonts.ui, fontSize: 24, color: c.muted }}>{label}</div>
    </div>
  )
}
const JetBrains: React.FC = () => {
  const wFix = wordAt('jetbrains', 'forty'), wCommit = wordAt('jetbrains', 'commit'), wTests = wordAt('jetbrains', 'commit', 0, 'e') + 0.5
  return (
  <AbsoluteFill>
    <Shot shot="tests" at={0.1} x={60} y={225} w={500} />
    <Shot shot="air1" at={L + 1.4} x={590} y={225} w={690} />
    <Shot shot="air2" at={L + 4.6} x={1310} y={225} w={555} />
    <div style={{ position: 'absolute', left: 60, bottom: 130, display: 'flex', gap: 26 }}>
      <Rise at={wFix}><Card style={{ padding: '24px 32px' }}><Stat value="48" label="issues fixed in JetBrains Air" accent /></Card></Rise>
      <Rise at={wCommit}><Card style={{ padding: '24px 32px' }}><Stat value="55" label="commits, each reviewed afterwards" /></Card></Rise>
      <Rise at={wTests}><Card style={{ padding: '24px 32px' }}><Stat value="575" label="tests passing (433 + 142)" /></Card></Rise>
    </div>
    <Chapter kicker="How it was built" title="PyCharm + Claude Agent in JetBrains Air" at={0.1} left={60} />
  </AbsoluteFill>
  )
}

// ---------------------------------------------------------------- 11. close
const Close: React.FC = () => {
  const t = useT()
  const end = timeline.scenes[timeline.scenes.length - 1].durationInFrames / 30
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 46, opacity: 1 - fade(t, end - 0.9, end - 0.1) }}>
      <Wordmark size={170} ray={fade(t, 0.1, 1.0)} />
      <Rise at={L + 1.0}><div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 76, color: c.ink, textTransform: 'uppercase', letterSpacing: '0.02em' }}>What they repeat, <span style={{ color: c.accent }}>with the rounds to prove it.</span></div></Rise>
      <Rise at={L + 2.6}><div style={{ fontFamily: fonts.ledger, fontSize: 36, color: c.ink2 }}>github.com/duongnq2798/sightline</div></Rise>
      <Rise at={L + 3.4}><div style={{ fontFamily: fonts.ui, fontSize: 26, color: c.muted }}>Cloud9 × JetBrains · Sky's The Limit Hackathon 2026 · official GRID VALORANT data</div></Rise>
    </AbsoluteFill>
  )
}

// ---------------------------------------------------------------- timeline
const SCENES: Record<string, { C: React.FC; captions: boolean }> = {
  hook: { C: Hook, captions: false },
  intro: { C: Intro, captions: true },
  haven: { C: Haven, captions: true },
  evidence: { C: Evidence, captions: true },
  honest: { C: Honest, captions: true },
  operator: { C: Operator, captions: true },
  selfscout: { C: SelfScout, captions: true },
  matchday: { C: MatchDay, captions: true },
  anyteam: { C: AnyTeam, captions: true },
  jetbrains: { C: JetBrains, captions: true },
  close: { C: Close, captions: false },
}

const Music: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig()
  const spans = timeline.scenes.map((s) => [s.from + s.voFrom, s.from + s.voFrom + Math.min(s.voSeconds, s.words[s.words.length - 1].e + 0.2) * fps])
  return (
    <Audio
      src={staticFile('audio/music.mp3')}
      volume={(f) => {
        const d = Math.min(...spans.map(([a, b]) => (f < a ? a - f : f > b ? f - b : 0)))
        const duck = interpolate(d, [0, 0.5 * fps], [0.11, 0.3], { extrapolateRight: 'clamp' })
        const fin = interpolate(f, [0, 1.2 * fps], [0, 1], { extrapolateRight: 'clamp' })
        const fout = interpolate(f, [durationInFrames - 3.5 * fps, durationInFrames - 0.2 * fps], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
        return duck * fin * fout
      }}
    />
  )
}

export const Demo: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: c.bg }}>
    <Backdrop />
    {timeline.scenes.map((s) => {
      const { C, captions } = SCENES[s.id]
      return (
        <Sequence key={s.id} name={s.id} from={s.from} durationInFrames={s.durationInFrames}>
          <C />
          <Sequence from={s.voFrom} layout="none"><Audio src={staticFile(s.vo)} /></Sequence>
          {captions && <Captions sceneId={s.id} lead={L} />}
        </Sequence>
      )
    })}
    <Music />
  </AbsoluteFill>
)

export type { Box }
export { FW }
