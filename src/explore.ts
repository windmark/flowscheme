import { values, type Collection, type Entry, type Facet } from './collections'
import type { Diagram } from './diagram/schema'

/** One choice for a place, and the entry it leads to. */
export type Swap = {
  entry: Entry
  /** Other places that this choice changes too. */
  also: Facet[]
  /** The choice needs another value of the first facet. */
  far: boolean
}

export const places = (c: Collection) => c.facets.filter((f) => f.slot)

const key = (e: Entry, f: Facet) => values(e, f.key).join('+')
const PREVALENCE = ['common', 'occasional', 'rare']

/** Every choice for a place. Each one leads to a real entry, the one that keeps the most of the other places. */
export function swaps(c: Collection, from: Entry, f: Facet): Swap[] {
  const others = places(c).filter((x) => x !== f)
  // An earlier facet weighs more than all later ones together.
  const cost = (e: Entry) => {
    const changed = others.reduce((sum, x) => sum * 2 + (key(e, x) === key(from, x) ? 0 : 1), 0)
    return changed * 10 + PREVALENCE.indexOf(e.guide?.prevalence ?? 'common')
  }
  const best = new Map<string, Entry>()
  for (const e of c.entries) {
    const old = best.get(key(e, f))
    if (!old || cost(e) < cost(old)) best.set(key(e, f), e)
  }
  best.set(key(from, f), from)
  return [...best.values()].map((entry) => {
    const also = others.filter((x) => key(entry, x) !== key(from, x))
    return { entry, also, far: also.includes(c.facets[0]) }
  })
}

/** The choices of a place in groups: the one a person came from, the ones that change nothing else, and the rest with the smallest changes first. */
export function swapGroups(c: Collection, from: Entry, f: Facet) {
  const all = swaps(c, from, f)
  return {
    from: all.find((s) => s.entry === from)!,
    only: all.filter((s) => s.entry !== from && !s.also.length),
    more: all.filter((s) => s.also.length).sort((a, b) => Number(a.far) - Number(b.far) || a.also.length - b.also.length),
  }
}

/** Parts that only the second diagram has. A part with another name counts as another part. */
export function newParts(from: Diagram, to: Diagram) {
  const id = (n: Diagram['nodes'][number]) => `${n.id}/${n.data.label.en}`
  const old = new Set(from.nodes.map(id))
  return to.nodes.filter((n) => !['junction', 'frame'].includes(n.data.symbol) && !old.has(id(n)))
}
