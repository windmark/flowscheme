// Prints the symbol sizes and ports of the app as JSON, so the Python scripts use the same values.
import { SYMBOLS } from '../../src/symbols.ts'

console.log(JSON.stringify(SYMBOLS))
