import type { SymbolId, Text } from './diagram/schema'

export type Side = 'top' | 'right' | 'bottom' | 'left'
export type Port = { id: string; side: Side; at: number }

type SymbolDef = {
  name: Text
  /** Default size. Only resizable symbols store their own size. */
  w: number
  h: number
  ports: Port[]
  resizable?: boolean
  /** Draw the box with the accent colour. */
  accent?: boolean
  /** Draw a small dot without a label. */
  dot?: boolean
}

const p = (id: string, side: Side, at = 0.5): Port => ({ id, side, at })

export const SYMBOLS: Record<SymbolId, SymbolDef> = {
  frame: { name: { en: 'Frame', de: 'Rahmen' }, w: 300, h: 200, ports: [], resizable: true },
  box: { name: { en: 'Box', de: 'Kasten' }, w: 120, h: 48, ports: [p('t', 'top'), p('r', 'right'), p('b', 'bottom'), p('l', 'left')], resizable: true },
  heat_pump: { name: { en: 'Heat pump (outdoor unit)', de: 'Wärmepumpe (Außeneinheit)' }, w: 140, h: 60, ports: [p('out', 'right', 0.3), p('in', 'right', 0.7)] },
  pump: { name: { en: 'Pump', de: 'Pumpe' }, w: 70, h: 32, ports: [p('in', 'left'), p('out', 'right')] },
  heater: { name: { en: 'Electric heater', de: 'Elektro-Heizstab' }, w: 90, h: 32, ports: [p('in', 'left'), p('out', 'right')] },
  valve_3way: { name: { en: '3-way valve', de: '3-Wege-Ventil' }, w: 70, h: 32, ports: [p('ab', 'left'), p('a', 'right'), p('b', 'bottom')] },
  buffer_tank: {
    name: { en: 'Buffer tank', de: 'Pufferspeicher' },
    w: 70,
    h: 120,
    ports: [p('l1', 'left', 0.2), p('l2', 'left', 0.8), p('r1', 'right', 0.2), p('r2', 'right', 0.8), p('b', 'bottom')],
    accent: true,
  },
  dhw_tank: {
    name: { en: 'Hot-water tank', de: 'Warmwasserspeicher' },
    w: 140,
    h: 80,
    ports: [p('coil_in', 'left', 0.55), p('coil_out', 'left', 0.85), p('hot', 'right', 0.15), p('circ', 'right', 0.5), p('cold', 'right', 0.9)],
  },
  radiator: { name: { en: 'Radiators', de: 'Heizkörper' }, w: 140, h: 56, ports: [p('in', 'left'), p('out', 'bottom')] },
  floor_heating: { name: { en: 'Floor heating', de: 'Fußbodenheizung' }, w: 140, h: 56, ports: [p('in', 'left'), p('out', 'bottom')] },
  expansion_vessel: { name: { en: 'Expansion vessel', de: 'Ausdehnungsgefäß' }, w: 120, h: 48, ports: [p('p', 'top')] },
  tap: { name: { en: 'Tap', de: 'Zapfstelle' }, w: 120, h: 40, ports: [p('in', 'left')] },
  sensor: { name: { en: 'Sensor', de: 'Fühler' }, w: 50, h: 28, ports: [p('p', 'bottom')] },
  junction: { name: { en: 'Junction', de: 'Abzweig' }, w: 12, h: 12, ports: [p('t', 'top'), p('r', 'right'), p('b', 'bottom'), p('l', 'left')], dot: true },
}
