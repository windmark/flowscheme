// Validates every diagram of the heating collection against the app's zod schema.
import { readFileSync, readdirSync } from 'node:fs'
import { Diagram } from '../../src/diagram/schema.ts'
import { SYMBOLS } from '../../src/symbols.ts'

const dir = new URL('../../collections/heating-hydraulics/', import.meta.url)
let bad = 0
for (const f of readdirSync(dir).filter((f) => f.includes('--') && f.endsWith('.json'))) {
  const raw = JSON.parse(readFileSync(new URL(f, dir), 'utf8'))
  const r = Diagram.safeParse(raw)
  const errs = r.success ? [] : r.error.issues.map((i) => `${i.path.join('.')}: ${i.message}`)
  if (r.success) {
    const nodes = Object.fromEntries(r.data.nodes.map((n) => [n.id, n]))
    for (const e of r.data.edges) {
      for (const [end, h] of [[e.source, e.sourceHandle], [e.target, e.targetHandle]]) {
        const ports = SYMBOLS[nodes[end].data.symbol].ports.map((p) => p.id)
        if (!ports.includes(h)) errs.push(`${e.id}: ${end} has no port ${h}`)
      }
    }
    for (const n of r.data.nodes) {
      if (n.data.symbol !== 'junction' && !n.data.label.en && n.data.symbol !== 'frame') errs.push(`${n.id}: no label`)
      for (const k of ['label', 'detail', 'explanation']) {
        const t = n.data[k]
        if ((t.en && !t.de) || (!t.en && t.de)) errs.push(`${n.id}.${k}: missing a language`)
      }
    }
  }
  if (errs.length) {
    bad++
    console.log(f)
    for (const e of errs) console.log('   ', e)
  }
}
console.log('files with schema errors:', bad)
process.exit(bad ? 1 : 0)
