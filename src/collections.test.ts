import { expect, test } from 'vitest'
import { COLLECTIONS, compareNames, facetIcons, filterEntries, groupEntries, loadDiagram } from './collections'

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
  expect(filterEntries(heating, '', { source: 'district' }).map((e) => e.id)).toContain('district--indirect--rad--tank-pump')
  const ufh = filterEntries(heating, '', { emitters: 'ufh' })
  expect(ufh.length).toBeGreaterThan(0)
  expect(ufh.every((e) => (e.emitters as string[]).includes('ufh'))).toBe(true)
})

test('search finds words in both languages, in tags and in facet labels', () => {
  const ids = (q: string) => filterEntries(heating, q, {}).map((e) => e.id)
  expect(ids('Fernwärme')).toContain('district--indirect--rad--tank-pump')
  expect(ids('district heating')).toContain('district--indirect--rad--tank-pump')
  expect(ids('Parallelpuffer').length).toBeGreaterThan(0)
  expect(ids('zzz nothing')).toEqual([])
})

test('each heating setup has a guide with sources, all four pictures and a short name that is unique in its group', () => {
  for (const { entries } of groupEntries(heating, heating.entries)) {
    const names = entries.map((e) => e.name?.en)
    expect(new Set(names).size).toBe(names.length)
  }
  for (const e of heating.entries) {
    expect(e.guide?.sources.length, e.id).toBeGreaterThan(0)
    expect(Object.keys(facetIcons(heating, e)).sort(), e.id).toEqual(['bottom', 'left', 'middle', 'right'])
  }
})

test('a verified guide names the person and the date', () => {
  for (const e of heating.entries) if (e.guide?.status === 'verified') expect(e.guide.verifiedBy && e.guide.verifiedOn, e.id).toBeTruthy()
})

test('no two heating setups have the same picture', () => {
  const pictures = heating.entries.map((e) => JSON.stringify(facetIcons(heating, e)))
  expect(pictures.filter((p, i) => pictures.indexOf(p) !== i)).toEqual([])
})

test('a checked guide names a source with a drawing', () => {
  for (const e of heating.entries) if (e.guide?.status === 'checked') expect(e.guide.sources.some((s) => s.drawing), e.id).toBe(true)
})

test('names in a comparison are as short as possible', () => {
  const e = (id: string) => heating.entries.find((x) => x.id === id)!
  const [direct, parallel, both] = ['hp-air--direct--rad--tank-3way', 'hp-air--buffer-parallel--rad--tank-3way', 'hp-air--buffer-parallel--rad-ufh--tank-3way'].map(e)
  expect(compareNames(heating, [direct, parallel]).map((n) => n.en)).toEqual(['No buffer', 'Parallel buffer'])
  // Heat source, hydraulics and hot water differ, but the heat source alone tells them apart.
  expect(compareNames(heating, [parallel, e('gas-boiler--direct--rad--tank-pump')]).map((n) => n.en)).toEqual(['Air heat pump', 'Gas boiler'])
  expect(compareNames(heating, [direct, parallel, both]).map((n) => n.en)).toEqual(['No buffer · Radiators', 'Parallel buffer · Radiators', 'Parallel buffer · Radiators + Floor heating'])
  expect(compareNames(heating, [parallel, both]).map((n) => n.de)).toEqual(['Heizkörper', 'Heizkörper + Fußbodenheizung'])
})
