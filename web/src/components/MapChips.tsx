// The map chip row (SELF_REVIEW issue 57). It stays on one line so the board keeps its four cards at 1440x900; when
// chips do not fit, a button at the right edge says how many are hidden and scrolls to them, so the overflow is
// visible rather than a chip cut at the edge.
import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

/** How many chips end beyond the visible right edge of the row (1 px of slack for sub-pixel layout). */
export function hiddenAfter(chipRights: number[], viewRight: number): number {
  return chipRights.filter((r) => r > viewRight + 1).length
}

/** The overflow button's text: "+2 maps", or null when every chip is in view. */
export function moreLabel(hidden: number): string | null {
  return hidden > 0 ? `+${hidden} ${hidden === 1 ? 'map' : 'maps'}` : null
}

export function MapChips({ children, label = 'Map' }: { children: ReactNode; label?: string }) {
  const row = useRef<HTMLDivElement>(null)
  const [hidden, setHidden] = useState(0)
  const measure = useCallback(() => {
    const el = row.current
    if (!el) return
    const left = el.getBoundingClientRect().left
    const rights = [...el.children].map((c) => c.getBoundingClientRect().right - left + el.scrollLeft)
    setHidden(hiddenAfter(rights, el.scrollLeft + el.clientWidth))
  }, [])
  useEffect(() => {
    const el = row.current
    if (!el) return
    const ro = new ResizeObserver(measure)
    ro.observe(el)
    el.addEventListener('scroll', measure, { passive: true })
    return () => { ro.disconnect(); el.removeEventListener('scroll', measure) }
  }, [measure])
  // The chips can change (another team, data arriving) without the row resizing: measure after every render.
  useEffect(measure)
  const more = moreLabel(hidden)
  return (
    <div className="chips-wrap">
      <div className="chips" role="group" aria-label={label} ref={row}>{children}</div>
      {more && (
        <button type="button" className="chips-more" onClick={() => row.current?.scrollBy({ left: row.current.clientWidth * 0.8, behavior: 'smooth' })}
          aria-label={`${more} not in view: scroll the map list`}>{more} ›</button>
      )}
    </div>
  )
}
