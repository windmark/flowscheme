/** Undo and redo stacks of document snapshots. */
export class History {
  private past: string[] = []
  private future: string[] = []
  current: string

  constructor(initial: string) {
    this.current = initial
  }

  /** Record a new state. Returns false when nothing changed. */
  push(next: string) {
    if (next === this.current) return false
    this.past.push(this.current)
    this.future = []
    this.current = next
    return true
  }

  undo() {
    const prev = this.past.pop()
    if (prev === undefined) return
    this.future.push(this.current)
    return (this.current = prev)
  }

  redo() {
    const next = this.future.pop()
    if (next === undefined) return
    this.past.push(this.current)
    return (this.current = next)
  }
}

const RUNTIME_KEYS = new Set(['selected', 'measured', 'dragging', 'resizing'])

/** JSON of a document without React Flow runtime state such as selection. */
export const snapshot = (doc: unknown) => JSON.stringify(doc, (k, v) => (RUNTIME_KEYS.has(k) ? undefined : v))
