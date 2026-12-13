import { useCallback, useEffect, useState } from 'react'
import { readPins, type Pin } from './pins'

export interface Async<T> { data: T | null; error: unknown; loading: boolean; reload: () => void }

/** Fetch with cancellation on dependency change; never shows stale data for a different scope. */
export function useAsync<T>(fn: () => Promise<T>, deps: unknown[]): Async<T> {
  const [state, setState] = useState<{ data: T | null; error: unknown; loading: boolean }>({ data: null, error: null, loading: true })
  const [nonce, setNonce] = useState(0)
  useEffect(() => {
    let alive = true
    setState({ data: null, error: null, loading: true })
    fn().then((d) => alive && setState({ data: d, error: null, loading: false }))
      .catch((e) => alive && setState({ data: null, error: e, loading: false }))
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, nonce])
  const reload = useCallback(() => setNonce((n) => n + 1), [])
  return { ...state, reload }
}

export function useLocalStorage<T>(key: string, initial: T): [T, (v: T) => void] {
  const [v, setV] = useState<T>(() => {
    try { const s = localStorage.getItem(key); return s ? (JSON.parse(s) as T) : initial } catch { return initial }
  })
  const set = useCallback((nv: T) => { setV(nv); try { localStorage.setItem(key, JSON.stringify(nv)) } catch { /* private mode */ } }, [key])
  return [v, set]
}

/** The match-sheet pins (localStorage ``sl.pins``), read defensively with ``pins.readPins``: old-shape pins are
 * migrated, entries that fail the shape check are dropped and counted (``dropped``) and the cleaned list is written
 * back. ``setPins`` takes an updater, so refreshes that finish together do not overwrite each other. */
export function useStoredPins(): { pins: Pin[]; setPins: (fn: (prev: Pin[]) => Pin[]) => void; dropped: number } {
  const [init] = useState(() => {
    let raw: unknown = null
    try { const s = localStorage.getItem('sl.pins'); raw = s ? JSON.parse(s) : null } catch { raw = 'unreadable' }
    const r = readPins(raw)
    try { if (raw !== null) localStorage.setItem('sl.pins', JSON.stringify(r.pins)) } catch { /* private mode */ }
    return r
  })
  const [pins, setV] = useState<Pin[]>(init.pins)
  const setPins = useCallback((fn: (prev: Pin[]) => Pin[]) => {
    setV((prev) => {
      const next = fn(prev)
      try { localStorage.setItem('sl.pins', JSON.stringify(next)) } catch { /* private mode */ }
      return next
    })
  }, [])
  return { pins, setPins, dropped: init.dropped }
}
