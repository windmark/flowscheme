import { getViewportForBounds } from '@xyflow/react'
import { toCanvas } from 'html-to-image'
import type { Diagram } from './diagram/schema'
import { boundsOf } from './diagram/tall'

export type LegendItem = { label: string; color: string; dashed: boolean }

const PAD = 24
const SCALE = 2

/** Resolve a CSS colour variable to the value the page shows now, light or dark. */
export function cssColor(name: string) {
  const s = document.createElement('span')
  s.style.color = `var(${name})`
  document.body.append(s)
  const c = getComputedStyle(s).color
  s.remove()
  return c
}

/** Download the whole diagram as a PNG with its title on top and the legend below. */
export async function exportPng(doc: Diagram, title: string, legend: LegendItem[], fileName: string) {
  const b = boundsOf(doc)
  const w = Math.ceil(Math.max(b.width + PAD * 2, 640))
  const h = Math.ceil(b.height + PAD * 2)
  const vp = getViewportForBounds(b, w, h, 1, 1, PAD / Math.min(w, h))
  const bg = cssColor('--bg')

  const diagram = await toCanvas(document.querySelector<HTMLElement>('.react-flow__viewport')!, {
    width: w,
    height: h,
    pixelRatio: SCALE,
    backgroundColor: bg,
    style: { width: `${w}px`, height: `${h}px`, transform: `translate(${vp.x}px, ${vp.y}px) scale(${vp.zoom})` },
  })

  const head = 48
  const foot = legend.length ? 36 : 0
  const out = document.createElement('canvas')
  out.width = diagram.width
  out.height = diagram.height + (head + foot) * SCALE
  const ctx = out.getContext('2d')!
  ctx.fillStyle = bg
  ctx.fillRect(0, 0, out.width, out.height)
  ctx.drawImage(diagram, 0, head * SCALE)
  ctx.scale(SCALE, SCALE)

  ctx.fillStyle = cssColor('--ink')
  ctx.font = '600 18px system-ui, -apple-system, sans-serif'
  ctx.fillText(title, PAD, 32)

  ctx.font = '12px system-ui, -apple-system, sans-serif'
  let x = PAD
  const y = head + h + foot / 2
  for (const item of legend) {
    ctx.strokeStyle = item.color
    ctx.lineWidth = 2
    ctx.setLineDash(item.dashed ? [6, 5] : [])
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.lineTo(x + 18, y)
    ctx.stroke()
    ctx.fillStyle = cssColor('--muted')
    ctx.fillText(item.label, x + 24, y + 4)
    x += 24 + ctx.measureText(item.label).width + 18
  }

  const blob = await new Promise<Blob | null>((r) => out.toBlob(r, 'image/png'))
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob!)
  a.download = fileName
  a.click()
  URL.revokeObjectURL(a.href)
}
