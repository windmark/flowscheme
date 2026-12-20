import type { Diagram } from './schema'

type Sel = { kind: 'node' | 'edge'; id: string } | { kind: 'marker'; id: string; edgeId: string } | null
type Edge = Diagram['edges'][number]

const addEdge = (ids: Set<string>, e: Edge, withMarkers = true) => {
  ids.add(e.id).add(e.source).add(e.target)
  if (withMarkers) e.data.markers.forEach((m) => ids.add(m.id))
}

const junctions = (doc: Diagram) => doc.nodes.filter((n) => n.data.symbol === 'junction').map((n) => n.id)

/** A junction only joins pipes, so a highlighted junction highlights every pipe and part it joins. */
function throughJunctions(doc: Diagram, ids: Set<string>) {
  const done = new Set<string>()
  for (let j = junctions(doc).find((j) => ids.has(j) && !done.has(j)); j; j = junctions(doc).find((j) => ids.has(j) && !done.has(j))) {
    done.add(j)
    doc.edges.filter((e) => e.source === j || e.target === j).forEach((e) => addEdge(ids, e))
  }
  return ids
}

/** Ids of the selected element and of the elements it touches, or null when nothing is selected. */
export function focusOf(doc: Diagram, sel: Sel): Set<string> | null {
  if (!sel) return null
  const ids = new Set([sel.id])
  const edge = (id: string) => doc.edges.find((e) => e.id === id)
  if (sel.kind === 'node') doc.edges.filter((e) => e.source === sel.id || e.target === sel.id).forEach((e) => addEdge(ids, e))
  if (sel.kind === 'edge') {
    const e = edge(sel.id)
    if (e) addEdge(ids, e)
  }
  if (sel.kind === 'marker') {
    const e = edge(sel.edgeId)
    if (e) addEdge(ids, e, false)
  }
  return throughJunctions(doc, ids)
}

/** Ids that a walkthrough step highlights: the listed ids, pipes between two listed parts, and the ends and fittings of highlighted pipes. */
export function stepFocus(doc: Diagram, focus: string[]): Set<string> {
  const ids = new Set(focus)
  // A junction between two listed parts counts as listed, so the pipes through it highlight too.
  for (const j of junctions(doc)) {
    const ends = doc.edges.filter((e) => e.source === j || e.target === j).map((e) => (e.source === j ? e.target : e.source))
    if (ends.filter((n) => ids.has(n)).length >= 2) ids.add(j)
  }
  for (const e of doc.edges) if (ids.has(e.id) || (ids.has(e.source) && ids.has(e.target))) addEdge(ids, e)
  return ids
}
