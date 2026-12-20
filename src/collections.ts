import { z } from 'zod'
import { Diagram, type Text } from './diagram/schema'

const TextSchema = z.object({ en: z.string().optional(), de: z.string().optional() })

const Meta = z.object({
  title: TextSchema,
  description: TextSchema.default({}),
  facets: z.array(z.object({ key: z.string(), label: TextSchema, values: z.record(z.string(), TextSchema) })).default([]),
})

const Entry = z
  .object({ id: z.string(), file: z.string(), title: TextSchema, summary: TextSchema.default({}), tags: z.array(z.string()).default([]) })
  .catchall(z.unknown())

export type Facet = z.infer<typeof Meta>['facets'][number]
export type Entry = z.infer<typeof Entry>
export type Collection = z.infer<typeof Meta> & { id: string; entries: Entry[] }
/** Selected value for each facet key. */
export type Filters = Record<string, string | undefined>

// The index and description of each collection are small and bundled. Diagrams load when someone opens them.
const metas = import.meta.glob('../collections/*/collection.json', { eager: true, import: 'default' })
const indexes = import.meta.glob('../collections/*/index.json', { eager: true, import: 'default' })
const files = import.meta.glob(['../collections/*/*.json', '!../collections/*/index.json', '!../collections/*/collection.json'], {
  import: 'default',
})

const dirOf = (path: string) => path.split('/')[2]

export const COLLECTIONS: Collection[] = Object.entries(metas).map(([path, meta]) => {
  const id = dirOf(path)
  return { id, ...Meta.parse(meta), entries: z.array(Entry).parse(indexes[`../collections/${id}/index.json`] ?? []) }
})

const loaded = new Map<string, Promise<Diagram>>()

/** Load one diagram of a collection, once. A diagram without own tags gets the tags of its index entry. */
export function loadDiagram(c: Collection, e: Entry): Promise<Diagram> {
  const path = `../collections/${c.id}/${e.file}`
  let p = loaded.get(path)
  if (!p) {
    const load = files[path]
    p = load ? load().then((raw) => Diagram.parse(raw)).then((d) => (d.tags.length ? d : { ...d, tags: e.tags })) : Promise.reject(new Error(`Missing file ${e.file}`))
    loaded.set(path, p)
  }
  return p
}

const values = (e: Entry, key: string) => {
  const v = e[key]
  return Array.isArray(v) ? v.map(String) : v === undefined ? [] : [String(v)]
}

/** Labels of an entry's value for a facet, in both languages. */
export const facetLabels = (f: Facet, e: Entry): Text[] => values(e, f.key).map((v) => f.values[v] ?? { en: v })

/** Entries that match every selected facet value and every word of the query. Search covers both languages. */
export function filterEntries(c: Collection, query: string, filters: Filters): Entry[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean)
  return c.entries.filter((e) => {
    if (c.facets.some((f) => filters[f.key] && !values(e, f.key).includes(filters[f.key]!))) return false
    const labels = c.facets.flatMap((f) => facetLabels(f, e)).flatMap((t) => [t.en, t.de])
    const hay = [e.title.en, e.title.de, e.summary.en, e.summary.de, ...e.tags, ...labels].join(' ').toLowerCase()
    return words.every((w) => hay.includes(w))
  })
}
