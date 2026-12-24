import { Easing, interpolate } from 'remotion'
import manifest from '../public/captures/manifest.json'
import timeline from './timeline.json'
import { easeInOut } from './theme'

export type Box = [number, number, number, number]
export const VW = 1440 // capture viewport, CSS px
export const VH = 900

type Shots = Record<string, { file: string; boxes: Record<string, number[] | null> }>
const shots = manifest.shots as Shots

export const shotFile = (id: string) => shots[id].file
export const boxOf = (id: string, name: string): Box => {
  const b = shots[id]?.boxes?.[name]
  if (!b) throw new Error(`no box ${id}.${name}`)
  return b as Box
}
export const extraBox = (name: 'havenChip' | 'ascentChip' | 'last10'): Box => (manifest as unknown as Record<string, Box>)[name]
export const replayFrames = (manifest as unknown as { replay: { frames: string[] } }).replay.frames

/** The match sheet as the browser printed it: one A4 page. */
export const sheetPrint = (manifest as unknown as { sheetPrint: string }).sheetPrint

export const scene = (id: string) => {
  const s = timeline.scenes.find((x) => x.id === id)
  if (!s) throw new Error(`no scene ${id}`)
  return s
}

/** Seconds into the scene at which the n-th word starting with `prefix` begins to be spoken. */
export const wordAt = (sceneId: string, prefix: string, nth = 0, edge: 's' | 'e' = 's') => {
  const s = scene(sceneId)
  const hits = s.words.filter((w) => w.w.toLowerCase().replace(/[^a-z0-9%']/g, '').startsWith(prefix.toLowerCase()))
  const w = hits[nth]
  if (!w) throw new Error(`no word ${prefix} in ${sceneId}`)
  return timeline.lead + w[edge]
}

// Camera: a key says "from `at` seconds, move over `dur` seconds to frame this box (or the whole capture)".
export type CamKey = { at: number; box?: Box; zoom?: number; dur?: number; pad?: number }
export type Cam = { cx: number; cy: number; z: number }

const target = (k: CamKey): Cam => {
  if (!k.box) return { cx: VW / 2, cy: VH / 2, z: k.zoom ?? 1 }
  const [x, y, w, h] = k.box
  const pad = k.pad ?? 40
  const z = k.zoom ?? Math.min(2.6, Math.max(1, Math.min(VW / (w + 2 * pad), VH / (h + 2 * pad))))
  return { cx: x + w / 2, cy: y + h / 2, z }
}

const clampCam = ({ cx, cy, z }: Cam): Cam => {
  const hw = VW / 2 / z
  const hh = VH / 2 / z
  return { z, cx: Math.min(VW - hw, Math.max(hw, cx)), cy: Math.min(VH - hh, Math.max(hh, cy)) }
}

export const camAt = (keys: CamKey[], t: number): Cam => {
  let cur = clampCam(target(keys[0] ?? { at: 0 }))
  for (const k of keys.slice(1)) {
    if (t < k.at) break
    const next = clampCam(target(k))
    const p = interpolate(t, [k.at, k.at + (k.dur ?? 1.1)], [0, 1], {
      extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(...easeInOut),
    })
    // Interpolate zoom in log space so zooming in and out feel even.
    const z = Math.exp(Math.log(cur.z) + (Math.log(next.z) - Math.log(cur.z)) * p)
    cur = clampCam({ cx: cur.cx + (next.cx - cur.cx) * p, cy: cur.cy + (next.cy - cur.cy) * p, z })
  }
  return cur
}

/** Where a capture point (CSS px) lands inside a frame of width `fw`, under camera `cam`. */
export const project = (cam: Cam, fw: number, x: number, y: number) => {
  const s = (fw / VW) * cam.z
  return { x: (x - (cam.cx - VW / 2 / cam.z)) * s, y: (y - (cam.cy - VH / 2 / cam.z)) * s, s }
}

export const center = (b: Box) => ({ x: b[0] + b[2] / 2, y: b[1] + b[3] / 2 })
export const union = (...bs: Box[]): Box => {
  const x0 = Math.min(...bs.map((b) => b[0])), y0 = Math.min(...bs.map((b) => b[1]))
  const x1 = Math.max(...bs.map((b) => b[0] + b[2])), y1 = Math.max(...bs.map((b) => b[1] + b[3]))
  return [x0, y0, x1 - x0, y1 - y0]
}
