import { ControlButton, Controls, useNodesInitialized, useReactFlow } from '@xyflow/react'
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from 'react'
import type { Diagram } from './diagram/schema'
import { boundsOf, pipePoints } from './diagram/tall'
import type { Selection } from './flow'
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

/** Size of the corner under the mode button and the room it gets, in diagram units. */
const CORNER = { w: 200, h: 80, room: 60 }
/** The same for the small button at the bottom left. */
const LEFT = { w: 45, h: 60 }

/** How far a finger can move a tall diagram. A part in a bottom corner gets room to stand above the button there. `cover` is the height of the card over the bottom of the canvas, in diagram units. */
export function tallLimits(d: Diagram, cover = 0) {
  const b = boundsOf(d)
  const [right, bottom] = [b.x + b.width + PAD, b.y + b.height + PAD]
  const corner = d.nodes.some((n) => {
    const [x, x1, y1] = [n.position.x, n.position.x + shapeOf(n).w, n.position.y + shapeOf(n).h]
    return (d.modes.length > 0 && x1 > right - CORNER.w && y1 > bottom - CORNER.h) || (x < b.x - PAD + LEFT.w && y1 > bottom - LEFT.h)
  })
  return [
    [b.x - PAD, b.y - PAD],
    [right, bottom + Math.max(cover, corner ? CORNER.room : 0)],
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
  /** Diagrams with the same group keep their scroll position when one replaces the other. */
  group: string
}

/** Shows a whole tall diagram, or as much as stays readable. It moves the diagram only if the card would hide an element in `ids`. */
export function TallFit({ of, ids, cover, group }: Props) {
  const t = useTr()
  const { setViewport, getViewport } = useReactFlow()
  const ready = useNodesInitialized()
  const box = useRef<HTMLSpanElement>(null)
  const seen = useRef('')
  const last = useRef({ group: '', rest: 0 })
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
      // A short diagram starts in the middle and a long one at its top.
      const rest = Math.max(-y0 * zoom, (z.H - (y1 - y0) * zoom) / 2 - y0 * zoom)
      // Later it stays where the person moved it. Another setup of the same comparison starts just as far from its own start.
      const moved = !to && seen.current && last.current.group === group && group ? now.y - last.current.rest : undefined
      let y = keep ? now.y : rest + (moved ?? 0)
      // Without a card it stays within the same limits as for a finger. An open card leaves room to scroll further.
      if (!cover) y = Math.min(rest, Math.max(Math.min(rest, z.H - y1 * zoom), y))
      last.current = { group, rest }
      const s = span(of, watch.split(','))
      const free = z.H - cover - 8
      if (s && s[1] * zoom + y > free) y = Math.max(free - s[1] * zoom, 8 - s[0] * zoom)
      else if (s && s[0] * zoom + y < 8) y = 8 - s[0] * zoom
      seen.current = key
      setViewport({ x, y, zoom }, { duration: keep || to ? 200 : 0 })
    },
    [of, id, watch, cover, group, limits, zooms, getViewport, setViewport],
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

/** Zoom for editing on a phone: a finger can hit a part and miss its ports. */
const EDIT_ZOOM = 0.9

/** Editing on a phone starts close to the selected part, or to the first part on the left. Later it keeps the selected part in view when the panel opens. */
export function EditZoom({ of, sel }: { of: Diagram; sel: Selection }) {
  const { setCenter, getViewport } = useReactFlow()
  const ready = useNodesInitialized()
  const box = useRef<HTMLSpanElement>(null)
  const started = useRef(false)
  const doc = useRef(of)
  useEffect(() => {
    doc.current = of
  })
  const id = sel?.kind === 'node' ? sel.id : undefined
  useEffect(() => {
    if (!ready) return
    const look = () => {
      // The person can leave before the next frame.
      const c = box.current?.closest('.canvas')
      if (!c) return
      const parts = doc.current.nodes.filter((n) => n.data.symbol !== 'frame')
      const n = parts.find((x) => x.id === id) ?? (started.current ? undefined : [...parts].sort((a, b) => a.position.x - b.position.x)[0])
      if (!n) return
      const { w, h } = shapeOf(n)
      const { x, y, zoom } = getViewport()
      const [left, top] = [n.position.x * zoom + x, n.position.y * zoom + y]
      const hidden = left < 0 || top < 0 || left + w * zoom > c.clientWidth || top + h * zoom > c.clientHeight
      // The first part stands on the left, so the view shows what comes after it.
      const ahead = started.current || id ? 0 : c.clientWidth / 2 / EDIT_ZOOM - w / 2 - 24
      if (!started.current || hidden) setCenter(n.position.x + w / 2 + ahead, n.position.y + h / 2, { zoom: started.current ? zoom : EDIT_ZOOM, duration: started.current ? 200 : 0 })
      started.current = true
    }
    const size = new ResizeObserver(() => requestAnimationFrame(look))
    size.observe(box.current!.closest('.canvas')!)
    return () => size.disconnect()
  }, [ready, id, setCenter, getViewport])
  return <span ref={box} hidden />
}
