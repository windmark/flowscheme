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
  const json = JSON.stringify(Diagram.parse(JSON.parse(snapshot(doc))))
  return PREFIX + toBase64url(await pipe(new TextEncoder().encode(json), new CompressionStream('deflate-raw')))
}

/** Diagram from a URL fragment, or undefined if the fragment is not a share link. Throws on a broken link. */
export async function fromFragment(hash: string) {
  if (!hash.startsWith(PREFIX)) return
  const json = new TextDecoder().decode(await pipe(fromBase64url(hash.slice(PREFIX.length)), new DecompressionStream('deflate-raw')))
  return Diagram.parse(JSON.parse(json))
}
