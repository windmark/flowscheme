import { expect, test } from 'vitest'
import { COLLECTIONS, loadDiagram, values, type Entry } from './collections'
import { newParts, places, swapGroups, swaps } from './explore'

const c = COLLECTIONS.find((x) => x.id === 'heating-hydraulics')!
const start = c.entries.find((e) => e.id === c.start)!
const facet = (k: string) => c.facets.find((f) => f.key === k)!

test('a choice names every other place that it changes', () => {
  for (const e of c.entries)
    for (const f of places(c))
      for (const s of swaps(c, e, f))
        for (const x of places(c)) if (x !== f) expect(String(values(s.entry, x.key)) !== String(values(e, x.key)), `${e.id} ${s.entry.id}`).toBe(s.also.includes(x))
})

test('a choice keeps the other places if such an entry exists', () => {
  const s = swaps(c, start, facet('emitters')).find((x) => values(x.entry, 'emitters').length === 2)!
  expect(s.entry.id).toBe('hp-air--buffer-parallel--rad-ufh--tank-3way')
  expect(s.also).toEqual([])
})

test('every entry can be reached from the start', () => {
  const seen = new Set<Entry>([start])
  for (const e of seen) for (const f of places(c)) for (const s of swaps(c, e, f)) seen.add(s.entry)
  expect(c.entries.filter((e) => !seen.has(e)).map((e) => e.id)).toEqual([])
})

test('new parts leave out what both diagrams have', async () => {
  const [a, b] = await Promise.all(['hp-air--direct--rad--tank-3way', c.start].map((id) => loadDiagram(c, c.entries.find((e) => e.id === id)!)))
  expect(newParts(a, b).map((n) => n.id).sort()).toEqual(['buffer', 'pc1'])
  expect(newParts(b, a)).toEqual([])
})

test('each part of a place exists in a diagram, and each entry shows a part of each place', async () => {
  const ids = await Promise.all(c.entries.map(async (e) => new Set((await loadDiagram(c, e)).nodes.map((n) => n.id))))
  for (const f of places(c)) for (const p of f.parts) expect(ids.some((s) => s.has(p)), p).toBe(true)
  for (const k of ['source', 'emitters', 'dhw']) for (const s of ids) expect(facet(k).parts.some((p) => s.has(p))).toBe(true)
})

test('the groups hold each choice once, and the start stays the first', () => {
  for (const f of places(c)) {
    const g = swapGroups(c, start, f)
    expect(g.from.entry).toBe(start)
    const all = [g.from, ...g.only, ...g.more].map((s) => s.entry.id)
    expect(all.sort()).toEqual(swaps(c, start, f).map((s) => s.entry.id).sort())
  }
})
