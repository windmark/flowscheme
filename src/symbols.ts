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
  mixing_valve: { name: { en: 'Mixing valve', de: 'Mischer' }, w: 70, h: 32, ports: [p('hot', 'left'), p('mix', 'right'), p('cold', 'bottom')] },
  heat_exchanger: {
    name: { en: 'Heat exchanger', de: 'Wärmetauscher' },
    w: 120,
    h: 80,
    ports: [p('a1', 'left', 0.25), p('a2', 'left', 0.75), p('b1', 'right', 0.25), p('b2', 'right', 0.75)],
  },
  separator: {
    name: { en: 'Hydraulic separator', de: 'Hydraulische Weiche' },
    w: 70,
    h: 120,
    ports: [p('l1', 'left', 0.2), p('l2', 'left', 0.8), p('r1', 'right', 0.2), p('r2', 'right', 0.8)],
  },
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
  dhw_tank_2coil: {
    name: { en: 'Hot-water tank with 2 coils', de: 'Warmwasserspeicher mit 2 Wendeln' },
    w: 140,
    h: 140,
    ports: [
      p('coil_in', 'left', 0.2),
      p('coil_out', 'left', 0.4),
      p('solar_in', 'left', 0.65),
      p('solar_out', 'left', 0.85),
      p('hot', 'right', 0.1),
      p('circ', 'right', 0.5),
      p('cold', 'right', 0.9),
    ],
  },
  combi_tank: {
    name: { en: 'Combi tank', de: 'Kombispeicher' },
    w: 140,
    h: 180,
    ports: [
      p('l1', 'left', 0.12),
      p('l2', 'left', 0.38),
      p('l3', 'left', 0.62),
      p('l4', 'left', 0.88),
      p('r1', 'right', 0.12),
      p('r2', 'right', 0.38),
      p('r3', 'right', 0.62),
      p('r4', 'right', 0.88),
      p('b1', 'bottom', 0.3),
      p('b2', 'bottom', 0.7),
    ],
    accent: true,
  },
  solar_collector: { name: { en: 'Solar collector', de: 'Solarkollektor' }, w: 140, h: 60, ports: [p('out', 'right', 0.3), p('in', 'right', 0.7)] },
  radiator: { name: { en: 'Radiators', de: 'Heizkörper' }, w: 140, h: 56, ports: [p('in', 'left'), p('out', 'bottom')] },
  floor_heating: { name: { en: 'Floor heating', de: 'Fußbodenheizung' }, w: 140, h: 56, ports: [p('in', 'left'), p('out', 'bottom')] },
  expansion_vessel: { name: { en: 'Expansion vessel', de: 'Ausdehnungsgefäß' }, w: 120, h: 48, ports: [p('p', 'top')] },
  tap: { name: { en: 'Tap', de: 'Zapfstelle' }, w: 120, h: 40, ports: [p('in', 'left')] },
  sensor: { name: { en: 'Sensor', de: 'Fühler' }, w: 50, h: 28, ports: [p('p', 'bottom')] },
  junction: { name: { en: 'Junction', de: 'Abzweig' }, w: 12, h: 12, ports: [p('t', 'top'), p('r', 'right'), p('b', 'bottom'), p('l', 'left')], dot: true },
}

export type Shape = { w: number; h: number; ports: Port[]; dot?: boolean }

/** Size and ports of a part on screen. The tall layout gives its parts their own shape in `turned`. It is never saved. */
export function shapeOf(n: { width?: number; height?: number; data: { symbol: SymbolId } }): Shape {
  const def = SYMBOLS[n.data.symbol]
  const turned = (n.data as { turned?: Shape }).turned
  return turned ?? { w: (def.resizable && n.width) || def.w, h: (def.resizable && n.height) || def.h, ports: def.ports, dot: def.dot }
}
