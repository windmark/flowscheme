import { COLLECTIONS, type Collection, type Entry } from './collections'

/** Everything that has its own URL. A share link keeps its diagram in the fragment, so it works on each path. */
export type Route =
  | { page: 'home' }
  | { page: 'mine' }
  | { page: 'library'; c?: Collection }
  | { page: 'setup'; c: Collection; e: Entry }
  /** `k` is the index of the setup on screen. */
  | { page: 'compare'; c: Collection; entries: Entry[]; k: number }

const BASE = import.meta.env.BASE_URL

export function toUrl(r: Route): string {
  switch (r.page) {
    case 'home':
      return BASE
    case 'mine':
      return `${BASE}my-diagram`
    case 'library':
      return BASE + (r.c?.id ?? 'library')
    case 'setup':
      return `${BASE}${r.c.id}/${r.e.id}`
    case 'compare':
      return `${BASE}${r.c.id}/compare?setups=${r.entries.map((e) => e.id).join(',')}${r.k ? `&show=${r.k + 1}` : ''}`
  }
}

/** The page of a URL. An unknown address goes to the nearest page that exists. */
export function fromUrl({ pathname, search }: { pathname: string; search: string }): Route {
  const [first, second] = pathname.slice(BASE.length).replace(/\.html$/, '').split('/')
  if (first === 'my-diagram') return { page: 'mine' }
  if (first === 'library') return { page: 'library' }
  const c = COLLECTIONS.find((x) => x.id === first)
  if (!c) return { page: 'home' }
  const entry = (id: string) => c.entries.find((x) => x.id === id)
  if (second === 'compare') {
    const query = new URLSearchParams(search)
    const entries = [...new Set(query.get('setups')?.split(',').flatMap((id) => entry(id) ?? []))].slice(0, 3)
    if (entries.length > 1) return { page: 'compare', c, entries, k: Math.max(0, Math.min(entries.length, Number(query.get('show')) || 1) - 1) }
  }
  const e = second && entry(second)
  return e ? { page: 'setup', c, e } : { page: 'library', c }
}
