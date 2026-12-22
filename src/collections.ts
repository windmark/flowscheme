import { z } from 'zod'
import { Diagram, type Text } from './diagram/schema'

const TextSchema = z.object({ en: z.string().optional(), de: z.string().optional() })

const Meta = z.object({
  title: TextSchema,
  description: TextSchema.default({}),
  /** Id of the entry that Explore shows first. */
  start: z.string().optional(),
  facets: z
    .array(
      z.object({
        key: z.string(),
        label: TextSchema,
        /** What the builder asks about this place, in plain words. */
        question: TextSchema.optional(),
        /** Place of this facet in the small picture of an entry. */
        slot: z.enum(['left', 'middle', 'right', 'bottom']).optional(),
        /** Ids of the parts that belong to this place. A tap on one offers to change the place. */
        parts: z.array(z.string()).default([]),
        values: z.record(z.string(), TextSchema.extend({ icon: z.string().optional(), short: TextSchema.optional() })),
      }),
    )
    .default([]),
})

const Source = z.object({
  title: z.string(),
  ref: z.string().default(''),
  url: z.url({ protocol: /^https?$/ }),
  /** This source has a drawing of the setup, and somebody compared the two. */
  drawing: z.boolean().default(false),
})

/** What a person should know before they choose this entry, and how far somebody checked it. */
const Guide = z.object({
  /** draft: from texts only. checked: compared with a published drawing. verified: a heating professional signed it off. */
  status: z.enum(['draft', 'checked', 'verified']),
  verifiedBy: z.string().optional(),
  verifiedOn: z.iso.date().optional(),
  prevalence: z.enum(['common', 'occasional', 'rare']),
  upside: TextSchema,
  downside: TextSchema,
  fitsWhen: z.array(TextSchema),
  avoidWhen: z.array(TextSchema),
  sources: z.array(Source),
})

const Entry = z
  .object({
    id: z.string(),
    file: z.string(),
    title: TextSchema,
    /** Short title for lists that already show the first facet as a heading. */
    name: TextSchema.optional(),
    summary: TextSchema.default({}),
    tags: z.array(z.string()).default([]),
    guide: Guide.optional(),
  })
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

export const values = (e: Entry, key: string) => {
  const v = e[key]
  return Array.isArray(v) ? v.map(String) : v === undefined ? [] : [String(v)]
}

/** Labels of an entry's value for a facet, in both languages. */
export const facetLabels = (f: Facet, e: Entry): Text[] => values(e, f.key).map((v) => f.values[v] ?? { en: v })

/** Like facetLabels, but with the short names for narrow places. */
export const shortLabels = (f: Facet, e: Entry): Text[] => values(e, f.key).map((v) => f.values[v]?.short ?? f.values[v] ?? { en: v })

/** Icon names of an entry for each place of its small picture. */
export function facetIcons(c: Collection, e: Entry): Partial<Record<NonNullable<Facet['slot']>, string[]>> {
  return Object.fromEntries(
    c.facets.flatMap((f) => {
      const icons = f.slot ? values(e, f.key).flatMap((v) => f.values[v]?.icon ?? []) : []
      return icons.length ? [[f.slot, icons]] : []
    }),
  )
}

/** The list in sections, one for each value of the first facet, in the order of the collection. */
export function groupEntries(c: Collection, list: Entry[]): { label?: Text; entries: Entry[] }[] {
  const [first] = c.facets
  if (!first) return [{ entries: list }]
  const keys = [...new Set([...Object.keys(first.values), ...list.map((e) => values(e, first.key)[0])])]
  return keys.flatMap((k) => {
    const entries = list.filter((e) => values(e, first.key)[0] === k)
    return entries.length ? [{ label: first.values[k] ?? { en: k }, entries }] : []
  })
}

/** Entries that match every selected facet value and every word of the query. Search covers both languages. */
export function filterEntries(c: Collection, query: string, filters: Filters): Entry[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean)
  return c.entries.filter((e) => {
    if (c.facets.some((f) => filters[f.key] && !values(e, f.key).includes(filters[f.key]!))) return false
    const labels = c.facets.flatMap((f) => facetLabels(f, e)).flatMap((t) => [t.en, t.de])
    const hay = [e.title.en, e.title.de, e.name?.en, e.name?.de, e.summary.en, e.summary.de, ...e.tags, ...labels].join(' ').toLowerCase()
    return words.every((w) => hay.includes(w))
  })
}

/** The places in which the entries of a comparison differ. */
export const differing = (c: Collection, entries: Entry[]) => c.facets.filter((f) => new Set(entries.map((e) => values(e, f.key).join())).size > 1)

/** A short name for each entry of a comparison: as few of the differing places as it takes to tell the entries apart. */
export function compareNames(c: Collection, entries: Entry[]): Text[] {
  const all = differing(c, entries)
  const apart = (fs: Facet[]) => new Set(entries.map((e) => fs.map((f) => values(e, f.key).join()).join('|'))).size === entries.length
  const one = all.find((f) => apart([f]))
  const facets = one ? [one] : all.slice(0, all.findIndex((_, i) => apart(all.slice(0, i + 1))) + 1)
  return entries.map((e) => {
    const name = (lang: 'en' | 'de') => facets.map((f) => facetLabels(f, e).map((l) => l[lang] ?? l.en).join(' + ')).join(' · ')
    return facets.length ? { en: name('en'), de: name('de') } : (e.name ?? e.title)
  })
}
