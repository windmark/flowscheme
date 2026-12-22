import { ControlButton, Controls, useNodesInitialized, useReactFlow } from '@xyflow/react'
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from 'react'
import type { Diagram } from './diagram/schema'
import { boundsOf, pipePoints } from './diagram/tall'
import type { Selection } from './flow'
import { useTr } from './i18n'
import { shapeOf } from './symbols'

const PHONE = '(max-width: 899px) and (orientation: portrait)'
/** True on a screen that is narrow and tall. */
export const useTallScreen = () =>
  useSyncExternalStore(
    (f) => {
      const m = matchMedia(PHONE)
      m.addEventListener('change', f)
      return () => m.removeEventListener('change', f)
    },
    () => matchMedia(PHONE).matches,
  )

const PAD = 14
const MAX_ZOOM = 1.25

/** Limits for a tall diagram: it fills the width, so a finger moves it up and down only. A zoom frees the other direction. */
export function tallLimits(d: Diagram) {
  const b = boundsOf(d)
  return [
    [b.x - PAD, b.y - PAD],
    [b.x + b.width + PAD, b.y + b.height + PAD],
  ] as [[number, number], [number, number]]
}

/** Top and bottom of the selected element. */
function span(d: Diagram, sel: Selection): [number, number] | undefined {
  if (!sel) return
  const n = sel.kind === 'node' && d.nodes.find((x) => x.id === sel.id)
  if (n) return [n.position.y, n.position.y + shapeOf(n).h]
  const e = d.edges.find((x) => x.id === ('edgeId' in sel ? sel.edgeId : sel.id))
  const ys = e && pipePoints(d, e).map((p) => p[1])
  return ys && [Math.min(...ys), Math.max(...ys)]
}

/** Fits a tall diagram to the width of the canvas. It keeps the scroll position, but it brings the selected element into view. */
export function TallFit({ of, sel, active }: { of: Diagram; sel: Selection; active: boolean }) {
  const t = useTr()
  const { setViewport, getViewport } = useReactFlow()
  const ready = useNodesInitialized()
  const box = useRef<HTMLSpanElement>(null)
  const seen = useRef('')
  const limits = useMemo(() => tallLimits(of), [of])
  const id = of.nodes.map((n) => n.id + n.position.x + n.position.y).join()

  const show = useCallback(
    (how: 'keep' | 'width' | 'whole') => {
      const c = box.current?.closest('.canvas')
      if (!c?.clientHeight) return
      const [W, H] = [c.clientWidth, c.clientHeight]
      const [[x0, y0], [x1, y1]] = limits
      const wide = Math.min(W / (x1 - x0), MAX_ZOOM)
      const now = getViewport()
      const key = `${id} ${W}`
      const zoom = how === 'whole' ? Math.min(wide, H / (y1 - y0)) : how === 'keep' && seen.current === key ? now.zoom : wide
      const x = how === 'keep' && seen.current === key ? now.x : (W - (x1 - x0) * zoom) / 2 - x0 * zoom
      let y = how === 'keep' && seen.current === key ? now.y : -y0 * zoom
      const s = how === 'keep' ? span(of, sel) : undefined
      if (s && (s[0] * zoom + y < 8 || s[1] * zoom + y > H - 8)) y = H / 2 - ((s[0] + s[1]) / 2) * zoom
      // A short diagram stands in the middle. A long one stops at its ends.
      y = (y1 - y0) * zoom <= H ? (H - (y1 - y0) * zoom) / 2 - y0 * zoom : Math.min(-y0 * zoom, Math.max(H - y1 * zoom, y))
      seen.current = key
      setViewport({ x, y, zoom }, { duration: how === 'keep' && zoom === now.zoom ? 200 : 0 })
    },
    [of, sel, id, limits, getViewport, setViewport],
  )

  useEffect(() => {
    if (!ready || !active) return
    const size = new ResizeObserver(() => requestAnimationFrame(() => show('keep')))
    size.observe(box.current!.closest('.canvas')!)
    return () => size.disconnect()
  }, [ready, active, show])
  useEffect(() => {
    if (!active) seen.current = ''
  }, [active])

  const toggle = () => {
    const c = box.current!.closest('.canvas')!
    const whole = Math.min(c.clientHeight / (limits[1][1] - limits[0][1]), c.clientWidth / (limits[1][0] - limits[0][0]), MAX_ZOOM)
    show(getViewport().zoom > whole + 0.01 ? 'whole' : 'width')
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
