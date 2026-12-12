import { useEffect, useMemo, useState, type ReactNode } from 'react'
import type { MapGeom } from '../api'

/** World (game cm) -> map cell coordinates. The SVG viewBox is in cells, so overlays share the raster's frame. */
export type Project = (x: number, y: number) => [number, number]

export function makeProject(g: MapGeom): Project {
  return (x, y) => [(x - g.origin.x) / g.cell_cm, (g.origin.y - y) / g.cell_cm]
}

const rasterCache = new Map<string, string>()

function rasterToDataUrl(g: MapGeom, rgb: string): string {
  const key = `${g.map}:${g.width}x${g.height}:${rgb}`
  const hit = rasterCache.get(key)
  if (hit) return hit
  const bin = atob(g.cells_b64)
  const canvas = document.createElement('canvas')
  canvas.width = g.width
  canvas.height = g.height
  const ctx = canvas.getContext('2d')!
  const img = ctx.createImageData(g.width, g.height)
  const [r, gg, b] = rgb.split(',').map((s) => parseInt(s.trim(), 10))
  for (let i = 0; i < bin.length; i++) {
    const v = bin.charCodeAt(i)
    img.data[i * 4] = r
    img.data[i * 4 + 1] = gg
    img.data[i * 4 + 2] = b
    // Flat floor with soft edges: a plan, not a heat map. Density only shapes the edge.
    img.data[i * 4 + 3] = Math.round(Math.min(1, v / 90) * 120)
  }
  ctx.putImageData(img, 0, 0)
  const url = canvas.toDataURL('image/png')
  rasterCache.set(key, url)
  return url
}

interface Props {
  geom: MapGeom
  children?: (p: Project, cellCm: number) => ReactNode
  showSites?: boolean
  showSpawns?: boolean
  label?: string
  siteNames?: Record<string, string>
}

/** The data-derived floor plan: no Riot artwork, drawn from every recorded player position on this map. */
export function MapView({ geom, children, showSites = true, showSpawns = true, label, siteNames }: Props) {
  const [floor, setFloor] = useState('150, 165, 184')
  useEffect(() => {
    const v = getComputedStyle(document.documentElement).getPropertyValue('--floor').trim()
    if (v) setFloor(v)
  }, [])
  const url = useMemo(() => rasterToDataUrl(geom, floor), [geom, floor])
  const p = useMemo(() => makeProject(geom), [geom])
  const u = 100 / geom.cell_cm // cells per metre
  return (
    <svg viewBox={`0 0 ${geom.width} ${geom.height}`} role="img" aria-label={label ?? `Data-derived floor plan of ${geom.map}`}>
      <image href={url} x={0} y={0} width={geom.width} height={geom.height} style={{ imageRendering: 'auto' }} />
      {showSites && geom.sites.map((s) => {
        const [x, y] = p(s.x, s.y)
        const r = Math.max(s.radius / geom.cell_cm, 6)
        return (
          <g key={s.id} aria-hidden="true">
            <circle cx={x} cy={y} r={r} fill="none" stroke="var(--line-strong)" strokeDasharray="2 3" vectorEffect="non-scaling-stroke" strokeWidth={1} />
            <text x={x} y={y - r - 2.2 * u < 4 * u ? y + r + 4.4 * u : y - r - 2.2 * u} textAnchor="middle" fontSize={3.4 * u} fill="var(--ink-2)" style={{ font: `600 ${3.4 * u}px var(--f-proclaim)`, letterSpacing: '.06em' }}>
              {(siteNames?.[s.id] ?? `SITE ${s.id}`).toUpperCase()}
            </text>
          </g>
        )
      })}
      {showSpawns && (['attacker', 'defender'] as const).map((side) => {
        const sp = geom.spawns[side]
        if (!sp) return null
        const [x, y] = p(sp.x, sp.y)
        return (
          <g key={side} aria-hidden="true">
            <rect x={x - 2.2 * u} y={y - 2.2 * u} width={4.4 * u} height={4.4 * u} rx={u}
              fill="none" stroke={side === 'attacker' ? 'var(--atk)' : 'var(--def)'} strokeWidth={1.5} vectorEffect="non-scaling-stroke" />
            <text x={x} y={y + 5.4 * u} textAnchor="middle" fill="var(--muted)" style={{ font: `${2.4 * u}px var(--f-ledger)` }}>
              {side === 'attacker' ? 'ATK SPAWN' : 'DEF SPAWN'}
            </text>
          </g>
        )
      })}
      {children?.(p, geom.cell_cm)}
    </svg>
  )
}

/** An aim ray: the product's mark. Solid = high confidence, dashed = medium, hollow end = low. */
export function Sightline({ x, y, dx, dy, length, color, confidence = 'high', width = 2 }: {
  x: number; y: number; dx: number; dy: number; length: number; color: string; confidence?: string; width?: number
}) {
  // Game y points up; SVG y points down.
  const ex = x + dx * length
  const ey = y - dy * length
  const dash = confidence === 'high' ? undefined : confidence === 'medium' ? '6 4' : '2 4'
  const ang = Math.atan2(ey - y, ex - x)
  const ah = length * 0.16
  const a1 = [ex - ah * Math.cos(ang - 0.45), ey - ah * Math.sin(ang - 0.45)]
  const a2 = [ex - ah * Math.cos(ang + 0.45), ey - ah * Math.sin(ang + 0.45)]
  return (
    <g>
      <line x1={x} y1={y} x2={ex} y2={ey} stroke={color} strokeWidth={width} strokeDasharray={dash} strokeLinecap="round" vectorEffect="non-scaling-stroke" />
      <polyline points={`${a1[0]},${a1[1]} ${ex},${ey} ${a2[0]},${a2[1]}`} fill="none" stroke={color} strokeWidth={width} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
    </g>
  )
}
