import React from 'react'
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion'
import { Box, CamKey, camAt, project, scene, VH, VW } from './lib'
import { c, ease, fonts } from './theme'

export const FW = 1600
export const FH = (FW * VH) / VW
const FX = (1920 - FW) / 2
const FY = 26

const ez = Easing.bezier(...ease)
const fade = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ez })

/** Seconds since the scene started (scene components are mounted inside a Sequence). */
export const useT = () => {
  const frame = useCurrentFrame()
  const { fps } = useVideoConfig()
  return frame / fps
}

export const Backdrop: React.FC = () => (
  <AbsoluteFill style={{
    backgroundColor: c.bg,
    backgroundImage: `radial-gradient(rgba(255,255,255,.055) 1px, transparent 1px), radial-gradient(1200px 700px at 50% 40%, rgba(198,242,74,.05), transparent 70%)`,
    backgroundSize: '28px 28px, 100% 100%',
  }} />
)

export type Layer = { src: string; at: number }
export type CursorKey = { at: number; x: number; y: number; click?: boolean; dur?: number }
export type Spot = { box: Box; from: number; to: number; spotlight?: boolean; label?: string }

/** One capture of the real app in a window frame, with a camera, a cursor and highlights. */
export const AppFrame: React.FC<{
  layers: Layer[]; cam: CamKey[]; cursor?: CursorKey[]; spots?: Spot[]; enter?: boolean; exitAt?: number; dim?: number; cursorHide?: number
  children?: React.ReactNode
}> = ({ layers, cam, cursor = [], spots = [], enter = true, exitAt, dim = 0, cursorHide, children }) => {
  const t = useT()
  const k = camAt(cam, t)
  const s = (FW / VW) * k.z
  const tx = -(k.cx - VW / 2 / k.z)
  const ty = -(k.cy - VH / 2 / k.z)
  const inP = enter ? fade(t, 0, 0.55) : 1
  const outP = exitAt === undefined ? 0 : fade(t, exitAt, exitAt + 0.4)
  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute', left: FX, top: FY, width: FW, height: FH, borderRadius: 16, overflow: 'hidden',
        border: `1px solid ${c.line}`, boxShadow: '0 40px 120px rgba(0,0,0,.65), 0 0 0 1px rgba(255,255,255,.03)',
        opacity: inP * (1 - outP), scale: String(0.965 + 0.035 * inP), background: c.bg,
      }}>
        <div style={{ position: 'absolute', left: 0, top: 0, width: VW, height: VH, transformOrigin: '0 0', transform: `scale(${s}) translate(${tx}px, ${ty}px)` }}>
          {layers.map((l, i) => {
            const next = layers[i + 1]
            const o = i === 0 ? 1 : fade(t, l.at, l.at + 0.3)
            const gone = next && t >= next.at + 0.3
            if (gone || (i > 0 && t < l.at)) return null
            return <Img key={l.src + i} src={staticFile(l.src)} style={{ position: 'absolute', inset: 0, width: VW, height: VH, opacity: o }} />
          })}
        </div>
        {dim > 0 && <AbsoluteFill style={{ background: `rgba(9,9,11,${dim})` }} />}
        {spots.map((sp, i) => <Spotlight key={i} spot={sp} cam={k} t={t} />)}
        {cursor.length > 0 && <Cursor keys={cursor} cam={k} t={t} hide={cursorHide} />}
      </div>
      {children}
    </AbsoluteFill>
  )
}

const Spotlight: React.FC<{ spot: Spot; cam: ReturnType<typeof camAt>; t: number }> = ({ spot, cam, t }) => {
  const o = fade(t, spot.from, spot.from + 0.35) * (1 - fade(t, spot.to, spot.to + 0.35))
  if (o <= 0) return null
  // Kept inside the frame, so a box at the page's edge still shows all four sides.
  const p = project(cam, FW, spot.box[0] - 6, spot.box[1] - 6)
  const a = { x: Math.max(6, p.x), y: Math.max(6, p.y) }
  const w = Math.min(FW - 8, p.x + (spot.box[2] + 12) * p.s) - a.x
  const h = Math.min(FH - 8, p.y + (spot.box[3] + 12) * p.s) - a.y
  return (
    <div style={{
      position: 'absolute', left: a.x, top: a.y, width: w, height: h, borderRadius: 10, opacity: o,
      border: `3px solid ${c.accent}`, boxShadow: `${spot.spotlight === false ? '' : '0 0 0 4000px rgba(9,9,11,.55),'} 0 0 28px rgba(198,242,74,.45)`,
    }}>
      {spot.label && (
        <div style={{
          position: 'absolute', ...(a.x + w > FW * 0.62 ? { right: -3 } : { left: -3 }), ...(a.y < 50 ? { bottom: -52 } : { top: -46 }), padding: '6px 12px', borderRadius: 8, background: c.accent, color: c.accentInk,
          fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 24, letterSpacing: '0.04em', textTransform: 'uppercase', whiteSpace: 'nowrap',
        }}>{spot.label}</div>
      )}
    </div>
  )
}

const Cursor: React.FC<{ keys: CursorKey[]; cam: ReturnType<typeof camAt>; t: number; hide?: number }> = ({ keys, cam, t, hide }) => {
  let x = keys[0].x, y = keys[0].y
  let clickT = -10
  for (const k of keys.slice(1)) {
    if (t < k.at) break
    const p = interpolate(t, [k.at, k.at + (k.dur ?? 0.7)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.45, 0, 0.2, 1) })
    x += (k.x - x) * p
    y += (k.y - y) * p
    if (k.click) clickT = k.at + (k.dur ?? 0.7)
  }
  const p = project(cam, FW, x, y)
  const since = t - clickT
  const ring = since >= 0 && since < 0.6 ? since / 0.6 : -1
  const press = since >= 0 && since < 0.18 ? 0.86 : 1
  const o = fade(t, keys[0].at, keys[0].at + 0.3) * (hide === undefined ? 1 : 1 - fade(t, hide, hide + 0.3))
  return (
    <>
      {ring >= 0 && (
        <div style={{
          position: 'absolute', left: p.x - 34, top: p.y - 34, width: 68, height: 68, borderRadius: 999,
          border: `3px solid ${c.accent}`, opacity: 1 - ring, scale: String(0.4 + ring * 0.9),
        }} />
      )}
      <svg width={36} height={36} viewBox="0 0 24 24" style={{ position: 'absolute', left: p.x - 4, top: p.y - 3, opacity: o, scale: String(press), transformOrigin: '4px 3px', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.6))' }}>
        <path d="M4 2 L4 19 L8.6 14.8 L11.6 21.4 L14.6 20 L11.7 13.6 L18 13.4 Z" fill={c.ink} stroke="#0b0b0d" strokeWidth={1.4} strokeLinejoin="round" />
      </svg>
    </>
  )
}

/** Chapter chip: what kind of moment this is in a team's week. */
export const Chapter: React.FC<{ kicker: string; title: string; at?: number; until?: number; left?: number }> = ({ kicker, title, at = 0.1, until, left = FX + 28 }) => {
  const t = useT()
  const o = fade(t, at, at + 0.5) * (until === undefined ? 1 : 1 - fade(t, until, until + 0.4))
  return (
    <div style={{
      position: 'absolute', left, top: FY + 82, opacity: o, translate: `${(1 - o) * -16}px 0`,
      display: 'flex', alignItems: 'center', gap: 14, padding: '12px 20px 12px 16px', borderRadius: 12,
      background: 'rgba(17,17,19,.92)', border: `1px solid ${c.accentMid}`, boxShadow: '0 18px 50px rgba(0,0,0,.5)',
    }}>
      <div style={{ width: 10, height: 10, borderRadius: 99, background: c.accent, boxShadow: `0 0 12px ${c.accent}` }} />
      <div>
        <div style={{ fontFamily: fonts.ledger, fontSize: 18, color: c.accent, letterSpacing: '0.06em', textTransform: 'uppercase' }}>{kicker}</div>
        <div style={{ fontFamily: fonts.proclaim, fontWeight: 600, fontSize: 38, color: c.ink, letterSpacing: '0.02em', textTransform: 'uppercase', lineHeight: 1.05 }}>{title}</div>
      </div>
    </div>
  )
}

/** Captions from the voice's word timings: one short line at a time, the spoken word in full ink. */
export const Captions: React.FC<{ sceneId: string; lead: number }> = ({ sceneId, lead }) => {
  const t = useT() - lead
  const words = scene(sceneId).words
  const lines: (typeof words)[] = []
  let cur: typeof words = []
  for (const w of words) {
    cur.push(w)
    const len = cur.map((x) => x.w).join(' ').length
    if (/[.?!:]$/.test(w.w) || len > 46 || (/,$/.test(w.w) && len > 26)) { lines.push(cur); cur = [] }
  }
  if (cur.length) lines.push(cur)
  // A single last word goes back to the line before it.
  for (let i = lines.length - 1; i > 0; i--) {
    if (lines[i].length === 1 && !/[.?!:]$/.test(lines[i - 1][lines[i - 1].length - 1].w)) lines.splice(i - 1, 2, [...lines[i - 1], ...lines[i]])
  }
  const line = lines.find((l, i) => t < (lines[i + 1]?.[0].s ?? l[l.length - 1].e + 0.6) && t >= l[0].s - 0.15)
  if (!line) return null
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 34, display: 'flex', justifyContent: 'center', pointerEvents: 'none' }}>
      <div style={{
        maxWidth: 1500, padding: '12px 26px', borderRadius: 14, background: 'rgba(9,9,11,.86)', border: `1px solid ${c.line}`,
        fontFamily: fonts.ui, fontWeight: 500, fontSize: 38, lineHeight: 1.3, color: c.muted, textAlign: 'center',
      }}>
        {line.map((w, i) => (
          <span key={i} style={{ color: t >= w.s - 0.05 ? c.ink : c.muted }}>{w.w}{i < line.length - 1 ? ' ' : ''}</span>
        ))}
      </div>
    </div>
  )
}

export const Wordmark: React.FC<{ size?: number; ray?: number }> = ({ size = 96, ray = 1 }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: size * 0.28 }}>
    {/* The app's own mark (web/public/favicon.svg); `ray` draws the sightline in. */}
    <svg width={size * 0.9} height={size * 0.9} viewBox="0 0 34 34">
      <rect width={34} height={34} rx={8} fill={c.surface2} />
      <circle cx={10} cy={24} r={2.8} fill={c.ink} />
      <line x1={10} y1={24} x2={10 + 16 * ray} y2={24 - 16 * ray} stroke={c.accent} strokeWidth={2.6} strokeLinecap="round" />
      {ray > 0.98 && <circle cx={26} cy={8} r={2.2} fill={c.accent} />}
    </svg>
    <div style={{ fontFamily: fonts.proclaim, fontWeight: 700, fontSize: size, letterSpacing: '0.04em', color: c.ink, textTransform: 'uppercase', lineHeight: 1 }}>Sightline</div>
  </div>
)
