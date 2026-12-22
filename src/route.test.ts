import { expect, test } from 'vitest'
import { COLLECTIONS } from './collections'
import { fromUrl, toUrl, type Route } from './route'

const [c] = COLLECTIONS
const [a, b] = c.entries
const parse = (url: string) => {
  const { pathname, search } = new URL(url, 'https://example.org')
  return fromUrl({ pathname, search })
}

test('each page survives the way to its URL and back', () => {
  const routes: Route[] = [
    { page: 'home' },
    { page: 'mine' },
    { page: 'library' },
    { page: 'library', c },
    { page: 'setup', c, e: a },
    { page: 'compare', c, entries: [a, b], k: 0 },
    { page: 'compare', c, entries: [b, a], k: 1 },
  ]
  for (const r of routes) expect(parse(toUrl(r))).toEqual(r)
})

test('an unknown address goes to the nearest page', () => {
  const at = (path: string) => parse(import.meta.env.BASE_URL + path)
  expect(at('nothing')).toEqual({ page: 'home' })
  expect(at(`${c.id}/nothing`)).toEqual({ page: 'library', c })
  expect(at(`${c.id}/compare?setups=${a.id},nothing`)).toEqual({ page: 'library', c })
  expect(at(`${c.id}/`)).toEqual({ page: 'library', c })
})
