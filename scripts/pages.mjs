// GitHub Pages serves files only. Thus each URL of src/route.ts gets its own copy of the page, with a title and a text for link previews.
import { copyFileSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'

const json = (path) => JSON.parse(readFileSync(path, 'utf8'))
const escape = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')
const html = readFileSync('dist/index.html', 'utf8')

function write(path, title, text = '') {
  mkdirSync(dirname(`dist/${path}`), { recursive: true })
  const head = [
    `<title>${escape(title)} · flowscheme</title>`,
    `<meta property="og:title" content="${escape(title)}" />`,
    `<meta name="description" property="og:description" content="${escape(text)}" />`,
  ].join('\n    ')
  writeFileSync(`dist/${path}.html`, html.replace(/<title>.*<\/title>/, () => head))
}

write('library', 'Library')
write('my-diagram', 'My diagram')
for (const id of readdirSync('collections')) {
  const c = json(`collections/${id}/collection.json`)
  write(id, c.title.en, c.description?.en)
  write(`${id}/index`, c.title.en, c.description?.en)
  write(`${id}/compare`, 'Comparison', c.title.en)
  for (const e of json(`collections/${id}/index.json`)) write(`${id}/${e.id}`, e.title.en, e.summary?.en)
}
// Any other address starts the app too, and the app goes to the nearest page.
copyFileSync('dist/index.html', 'dist/404.html')
