import { expect, test } from 'vitest'
import { COLLECTIONS, filterEntries, loadDiagram } from './collections'

const heating = COLLECTIONS.find((c) => c.id === 'heating-hydraulics')!

test('every diagram of every collection loads and is valid', async () => {
  expect(heating.entries.length).toBeGreaterThan(0)
  for (const c of COLLECTIONS) for (const e of c.entries) await expect(loadDiagram(c, e)).resolves.toBeTruthy()
})

test('a diagram without own tags gets the tags of its entry', async () => {
  const e = heating.entries[0]
  expect((await loadDiagram(heating, e)).tags).toEqual(e.tags)
})

test('filters match single values and list values', () => {
  expect(filterEntries(heating, '', { source: 'district' }).map((e) => e.id)).toEqual(['district--indirect--rad--tank-3way'])
  const ufh = filterEntries(heating, '', { emitters: 'ufh' })
  expect(ufh.length).toBeGreaterThan(0)
  expect(ufh.every((e) => (e.emitters as string[]).includes('ufh'))).toBe(true)
})

test('search finds words in both languages, in tags and in facet labels', () => {
  const ids = (q: string) => filterEntries(heating, q, {}).map((e) => e.id)
  expect(ids('Fernwärme')).toContain('district--indirect--rad--tank-3way')
  expect(ids('district heating')).toContain('district--indirect--rad--tank-3way')
  expect(ids('Parallelpuffer').length).toBeGreaterThan(0)
  expect(ids('zzz nothing')).toEqual([])
})
