// Writes the published JSON Schema. Run: npm run schema
import { writeFileSync } from 'node:fs'
import { jsonSchema } from '../src/diagram/schema.ts'

writeFileSync('public/diagram.schema.json', JSON.stringify(jsonSchema(), null, 2) + '\n')
