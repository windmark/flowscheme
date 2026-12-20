import { Diagram } from '../diagram/schema'
import { snapshot } from '../history'
import raw from './heat-pump.json'

export const EXAMPLE = Diagram.parse(raw)
const json = snapshot(EXAMPLE)

/** Short id of the current example. It changes when the example changes. */
export const EXAMPLE_VERSION = [...json].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7).toString(36)

/** True when a saved diagram is an older copy of the example, and the user has not decided about the current one yet. */
export const isOldExample = (saved: Diagram, seenVersion: string | null) =>
  seenVersion !== EXAMPLE_VERSION && saved.title.en === EXAMPLE.title.en && snapshot(saved) !== json
