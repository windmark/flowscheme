// Validates every catalog diagram against the app's zod schema. Usage: node validate.mjs <repo> <dir>
import { readFileSync, readdirSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const [repo, dir] = process.argv.slice(2)
const { Diagram } = await import(pathToFileURL(resolve(repo, 'src/diagram/schema.ts')).href)
const { SYMBOLS } = await import(pathToFileURL(resolve(repo, 'src/symbols.ts')).href)
let bad = 0
for (const f of readdirSync(dir).filter((f) => f.endsWith('.json') && f !== 'index.json' && f !== 'collection.json')) {
  const raw = JSON.parse(readFileSync(join(dir, f), 'utf8'))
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
