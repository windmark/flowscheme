import type { Diagram } from './schema'

type Sel = { kind: 'node' | 'edge'; id: string } | { kind: 'marker'; id: string; edgeId: string } | null

/** Ids of the selected element and of the elements it touches, or null when nothing is selected. */
export function focusOf(doc: Diagram, sel: Sel): Set<string> | null {
  if (!sel) return null
  const ids = new Set([sel.id])
  const addEdge = (id: string, withMarkers: boolean) => {
    const e = doc.edges.find((e) => e.id === id)
    if (!e) return
    ids.add(e.id).add(e.source).add(e.target)
    if (withMarkers) e.data.markers.forEach((m) => ids.add(m.id))
  }
  if (sel.kind === 'node') doc.edges.filter((e) => e.source === sel.id || e.target === sel.id).forEach((e) => addEdge(e.id, true))
  if (sel.kind === 'edge') addEdge(sel.id, true)
  if (sel.kind === 'marker') addEdge(sel.edgeId, false)
  return ids
}
