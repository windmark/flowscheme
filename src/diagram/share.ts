import { snapshot } from '../history'
import { Diagram } from './schema'

// The version in the prefix lets a later short-link store use its own prefix.
const PREFIX = '#d=1.'

async function pipe(bytes: Uint8Array<ArrayBuffer>, stream: CompressionStream | DecompressionStream) {
  return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer())
}

const toBase64url = (bytes: Uint8Array) => {
  let s = ''
  for (const b of bytes) s += String.fromCharCode(b)
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
}

const fromBase64url = (s: string) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0))

/** URL fragment that contains the whole diagram. */
export async function toFragment(doc: Diagram) {
  const json = snapshot(doc)
  return PREFIX + toBase64url(await pipe(new TextEncoder().encode(json), new CompressionStream('deflate-raw')))
}

/** Why a share link cannot be opened. `broken`: the link is cut off or changed. Otherwise the first schema problem. */
export class LinkError extends Error {}

/** Diagram from a URL fragment, or undefined if the fragment is not a share link. Throws a LinkError on a bad link. */
export async function fromFragment(hash: string) {
  if (!hash.startsWith(PREFIX)) return
  let data: unknown
  try {
    const bytes = await pipe(fromBase64url(hash.slice(PREFIX.length)), new DecompressionStream('deflate-raw'))
    data = JSON.parse(new TextDecoder().decode(bytes))
  } catch {
    throw new LinkError('broken')
  }
  const r = Diagram.safeParse(data)
  if (!r.success) throw new LinkError(r.error.issues[0].message)
  return r.data
}
