import { ControlButton, Controls, useNodesInitialized, useReactFlow } from '@xyflow/react'
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from 'react'
import type { Diagram } from './diagram/schema'
import { boundsOf, pipePoints } from './diagram/tall'
import { useTr } from './i18n'
import { shapeOf } from './symbols'

const useMedia = (query: string) =>
  useSyncExternalStore(
    (f) => {
      const m = matchMedia(query)
      m.addEventListener('change', f)
      return () => m.removeEventListener('change', f)
    },
    () => matchMedia(query).matches,
  )
/** True on a phone or another small screen. */
export const useSmallScreen = () => useMedia('(max-width: 899px)')
/** True on a small screen that is held upright. */
export const useTallScreen = () => useMedia('(max-width: 899px) and (orientation: portrait)')

const PAD = 14
const MAX_ZOOM = 1.25
/** The smallest zoom that still shows labels of about 8 pixels. A larger diagram scrolls instead. */
const MIN_ZOOM = 0.62
/** Zoom of a diagram that scrolls anyway. */
const SCROLL_ZOOM = 0.8

/** How far a finger can move a tall diagram. `cover` is the height of the card over the bottom of the canvas, in diagram units. */
export function tallLimits(d: Diagram, cover = 0) {
  const b = boundsOf(d)
  return [
    [b.x - PAD, b.y - PAD],
    [b.x + b.width + PAD, b.y + b.height + PAD + cover],
  ] as [[number, number], [number, number]]
}

/** Top and bottom of some elements. */
function span(d: Diagram, ids: string[]): [number, number] | undefined {
  const ys = [
    ...d.nodes.filter((n) => ids.includes(n.id)).flatMap((n) => [n.position.y, n.position.y + shapeOf(n).h]),
    ...d.edges.filter((e) => ids.includes(e.id)).flatMap((e) => pipePoints(d, e).map((p) => p[1])),
  ]
  return ys.length ? [Math.min(...ys), Math.max(...ys)] : undefined
}

type Props = {
  of: Diagram
  /** Elements to keep in view. */
  ids: string[]
  /** Height of the card over the bottom of the canvas, in pixels. */
  cover: number
}

/** Shows a whole tall diagram, or as much as stays readable. It moves the diagram only if the card would hide an element in `ids`. */
export function TallFit({ of, ids, cover }: Props) {
  const t = useTr()
  const { setViewport, getViewport } = useReactFlow()
  const ready = useNodesInitialized()
  const box = useRef<HTMLSpanElement>(null)
  const seen = useRef('')
  const limits = useMemo(() => tallLimits(of), [of])
  const id = of.nodes.map((n) => n.id + n.position.x + n.position.y).join()
  const watch = ids.join()

  const zooms = useCallback(() => {
    const c = box.current!.closest('.canvas')!
    const [W, H] = [c.clientWidth, c.clientHeight]
    const width = Math.min(W / (limits[1][0] - limits[0][0]), MAX_ZOOM)
    const whole = Math.min(width, H / (limits[1][1] - limits[0][1]))
    return { W, H, width, whole, start: whole >= Math.min(MIN_ZOOM, width) ? whole : Math.min(width, SCROLL_ZOOM) }
  }, [limits])

  const show = useCallback(
    (to?: 'width' | 'whole') => {
      if (!box.current?.closest('.canvas')?.clientHeight) return
      const z = zooms()
      const [[x0, y0], [x1, y1]] = limits
      const now = getViewport()
      const key = `${id} ${z.W} ${z.H}`
      const keep = !to && seen.current === key
      const zoom = to ? z[to] : keep ? now.zoom : z.start
      const x = keep ? now.x : (z.W - (x1 - x0) * zoom) / 2 - x0 * zoom
      // A short diagram stands in the middle. A long one stops at its ends.
      const short = (y1 - y0) * zoom <= z.H + 1
      let y = short ? (z.H - (y1 - y0) * zoom) / 2 - y0 * zoom : Math.min(-y0 * zoom, Math.max(z.H - y1 * zoom, keep ? now.y : Infinity))
      const s = span(of, watch.split(','))
      const free = z.H - cover - 8
      if (s && s[1] * zoom + y > free) y = Math.max(free - s[1] * zoom, 8 - s[0] * zoom)
      else if (s && s[0] * zoom + y < 8) y = 8 - s[0] * zoom
      seen.current = key
      setViewport({ x, y, zoom }, { duration: keep || to ? 200 : 0 })
    },
    [of, id, watch, cover, limits, zooms, getViewport, setViewport],
  )

  useEffect(() => {
    if (!ready) return
    const size = new ResizeObserver(() => requestAnimationFrame(() => show()))
    size.observe(box.current!.closest('.canvas')!)
    return () => size.disconnect()
  }, [ready, show])

  const toggle = () => {
    const { width, whole } = zooms()
    show(getViewport().zoom < (width + whole) / 2 ? 'width' : 'whole')
  }
  return (
    <>
      <span ref={box} hidden />
      <Controls showZoom={false} showFitView={false} showInteractive={false}>
        <ControlButton aria-label={t('fit')} title={t('fit')} onClick={toggle}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M8 6l4-4 4 4M12 2v20M8 18l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="2.500" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </ControlButton>
      </Controls>
    </>
  )
}
