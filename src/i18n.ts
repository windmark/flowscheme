import { createContext, useContext } from 'react'
import type { Text } from './diagram/schema'

export type Lang = 'en' | 'de'

export const LangContext = createContext<Lang>('en')

export const initialLang = (): Lang => (navigator.language.startsWith('de') ? 'de' : 'en')

export const tr = (t: Text | undefined, lang: Lang) => t?.[lang] || t?.en || t?.de || ''

export const UI = {
  hint: {
    en: 'Tap a part, pipe or fitting to read what it does.',
    de: 'Tippe auf ein Bauteil, ein Rohr oder eine Armatur, um zu lesen, was es tut.',
  },
  disclaimer: {
    en: 'A user made this diagram. Nobody checked it. It does not replace advice from an installer.',
    de: 'Ein Nutzer hat dieses Schema erstellt. Niemand hat es geprüft. Es ersetzt keine Beratung durch einen Fachbetrieb.',
  },
  all: { en: 'All', de: 'Alle' },
  edit: { en: 'Edit', de: 'Bearbeiten' },
  done: { en: 'Done', de: 'Fertig' },
  add: { en: '+ Part', de: '+ Bauteil' },
  undo: { en: 'Undo', de: 'Rückgängig' },
  redo: { en: 'Redo', de: 'Wiederholen' },
  delete: { en: 'Delete', de: 'Löschen' },
  newDiagram: { en: 'New diagram', de: 'Neues Schema' },
  loadExample: { en: 'Load example', de: 'Beispiel laden' },
  importJson: { en: 'Import JSON', de: 'JSON importieren' },
  exportImage: { en: 'Save as image', de: 'Als Bild speichern' },
  exportJson: { en: 'Export JSON', de: 'JSON exportieren' },
  confirmReplace: { en: 'Replace the current diagram?', de: 'Das aktuelle Schema ersetzen?' },
  invalidFile: { en: 'This file is not a valid diagram:', de: 'Diese Datei ist kein gültiges Schema:' },
  title: { en: 'Title', de: 'Titel' },
  label: { en: 'Label', de: 'Beschriftung' },
  name: { en: 'Name', de: 'Name' },
  detail: { en: 'Second line', de: 'Zweite Zeile' },
  number: { en: 'Number', de: 'Nummer' },
  explanation: { en: 'Explanation', de: 'Erklärung' },
  description: { en: 'Description', de: 'Beschreibung' },
  pipeKind: { en: 'Pipe type', de: 'Rohrart' },
  modes: { en: 'Modes', de: 'Betriebsarten' },
  activeIn: { en: 'Carries flow in', de: 'Durchflossen bei' },
  addMode: { en: 'Add mode', de: 'Betriebsart hinzufügen' },
  newMode: { en: 'New mode', de: 'Neue Betriebsart' },
  addFitting: { en: 'Add fitting', de: 'Armatur hinzufügen' },
  removeBends: { en: 'Remove bends', de: 'Knicke entfernen' },
  autoRoute: { en: 'Route around parts automatically', de: 'Automatisch um Bauteile führen' },
  tidy: { en: 'Tidy pipes', de: 'Rohre ordnen' },
  confirmTidy: {
    en: 'Route all pipes around the parts? Your own bends go away. Undo brings them back.',
    de: 'Alle Rohre um die Bauteile führen? Deine eigenen Knicke gehen verloren. Rückgängig holt sie zurück.',
  },
  position: { en: 'Position on the pipe', de: 'Position auf dem Rohr' },
  close: { en: 'Close', de: 'Schließen' },
  textLang: {
    en: 'You edit the English texts. Tap DE to edit the German texts.',
    de: 'Du bearbeitest die deutschen Texte. Tippe auf EN, um die englischen Texte zu bearbeiten.',
  },
  editHint: {
    en: 'Tap a part or pipe to edit it. To draw a pipe, tap a port and then a second port. On a selected pipe, tap + to add a bend. Double-tap a bend to remove it.',
    de: 'Tippe auf ein Bauteil oder Rohr, um es zu bearbeiten. Für ein neues Rohr tippe auf einen Anschluss und dann auf einen zweiten. Bei einem ausgewählten Rohr fügt + einen Knick hinzu. Doppeltippe auf einen Knick, um ihn zu entfernen.',
  },
  shareLink: { en: 'Share link', de: 'Link teilen' },
  linkCopied: { en: 'The link is in your clipboard.', de: 'Der Link ist in der Zwischenablage.' },
  invalidLink: { en: 'This link does not contain a valid diagram:', de: 'Dieser Link enthält kein gültiges Schema:' },
  sharedView: { en: 'You see a shared diagram. Your own diagram is still saved.', de: 'Du siehst ein geteiltes Schema. Dein eigenes Schema bleibt gespeichert.' },
  editCopy: { en: 'Edit a copy', de: 'Kopie bearbeiten' },
  legend: { en: 'Legend', de: 'Legende' },
  hidePanel: { en: 'Hide', de: 'Ausblenden' },
  showPanel: { en: 'Show the panel', de: 'Bereich anzeigen' },
  walkthrough: { en: 'Walkthrough', de: 'Rundgang' },
  step: { en: 'Step', de: 'Schritt' },
  of: { en: 'of', de: 'von' },
  back: { en: 'Back', de: 'Zurück' },
  next: { en: 'Next', de: 'Weiter' },
  finish: { en: 'Finish', de: 'Beenden' },
  highlight: { en: 'Highlight', de: 'Hervorheben' },
  noMode: { en: 'No mode', de: 'Keine Betriebsart' },
  addStep: { en: 'Add step', de: 'Schritt hinzufügen' },
  moveUp: { en: 'Move up', de: 'Nach oben' },
  brokenLink: {
    en: 'This link is cut off or changed. Copy the whole link again, or ask for a new one.',
    de: 'Dieser Link ist abgeschnitten oder verändert. Kopiere den ganzen Link noch einmal oder bitte um einen neuen.',
  },
  notJson: { en: 'This file is not a JSON file.', de: 'Diese Datei ist keine JSON-Datei.' },
  newExample: {
    en: 'There is a newer version of the example. Your saved copy has the old layout.',
    de: 'Es gibt eine neuere Version des Beispiels. Deine gespeicherte Kopie hat das alte Layout.',
  },
  loadNewExample: { en: 'Load the new example', de: 'Neues Beispiel laden' },
  keepMine: { en: 'Keep my copy', de: 'Meine Kopie behalten' },
  tags: { en: 'Tags', de: 'Schlagwörter' },
  addTag: { en: 'Add a tag and press Enter', de: 'Schlagwort eingeben und Enter drücken' },
  removeTag: { en: 'Remove tag', de: 'Schlagwort entfernen' },
  library: { en: 'Library', de: 'Bibliothek' },
  openLibrary: { en: 'Open the library', de: 'Bibliothek öffnen' },
  searchAll: { en: 'Search all diagrams', de: 'Alle Schemas durchsuchen' },
  searchCollection: { en: 'Search, e.g. buffer or Fußbodenheizung', de: 'Suchen, z. B. Puffer oder floor heating' },
  collections: { en: 'Collections', de: 'Sammlungen' },
  onThisDevice: { en: 'On this device', de: 'Auf diesem Gerät' },
  savedHere: { en: 'Saved in this browser', de: 'In diesem Browser gespeichert' },
  diagrams: { en: 'diagrams', de: 'Schemas' },
  collectionReadOnly: { en: 'Collection · read only', de: 'Sammlung · nur lesen' },
  filters: { en: 'Filters', de: 'Filter' },
  clearAll: { en: 'Clear all', de: 'Alle löschen' },
  show: { en: 'Show', de: 'Zeige' },
  noMatch: { en: 'No diagram matches.', de: 'Kein Schema passt.' },
  open: { en: 'Open', de: 'Öffnen' },
  previous: { en: 'Previous diagram', de: 'Vorheriges Schema' },
  nextDiagram: { en: 'Next diagram', de: 'Nächstes Schema' },
  fromCollection: {
    en: 'This diagram is from a collection. Changes are not saved. Tap Edit a copy to make it your own.',
    de: 'Dieses Schema stammt aus einer Sammlung. Änderungen werden nicht gespeichert. Tippe auf Kopie bearbeiten, um es zu übernehmen.',
  },
  untitled: { en: 'Untitled diagram', de: 'Unbenanntes Schema' },
  kind_flow: { en: 'Flow', de: 'Vorlauf' },
  kind_return: { en: 'Return', de: 'Rücklauf' },
  kind_dhw: { en: 'Hot water', de: 'Warmwasser' },
  kind_cold: { en: 'Cold water', de: 'Kaltwasser' },
  kind_circulation: { en: 'Circulation', de: 'Zirkulation' },
  kind_refrigerant: { en: 'Refrigerant', de: 'Kältemittel' },
  kind_other: { en: 'Other', de: 'Sonstige' },
} satisfies Record<string, Text>

export function useTr() {
  const lang = useContext(LangContext)
  return (t: Text | keyof typeof UI | undefined) => tr(typeof t === 'string' ? UI[t] : t, lang)
}
