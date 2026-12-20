import type { ReactNode } from 'react'
import type { SymbolId, Text } from './diagram/schema'

export type Side = 'top' | 'right' | 'bottom' | 'left'
export type Port = { id: string; side: Side; at: number }

type SymbolDef = {
  name: Text
  w: number
  h: number
  ports: Port[]
  draw: (w: number, h: number) => ReactNode
  resizable?: boolean
  labelInside?: boolean
}

const p = (id: string, side: Side, at = 0.5): Port => ({ id, side, at })

export const SYMBOLS: Record<SymbolId, SymbolDef> = {
  frame: {
    name: { en: 'Frame', de: 'Rahmen' },
    w: 300,
    h: 200,
    ports: [],
    resizable: true,
    labelInside: true,
    draw: (w, h) => <rect className="frame" x={1} y={1} width={w - 2} height={h - 2} rx={10} />,
  },
  box: {
    name: { en: 'Box', de: 'Kasten' },
    w: 100,
    h: 50,
    ports: [p('t', 'top'), p('r', 'right'), p('b', 'bottom'), p('l', 'left')],
    resizable: true,
    labelInside: true,
    draw: (w, h) => <rect x={1} y={1} width={w - 2} height={h - 2} rx={6} />,
  },
  heat_pump: {
    name: { en: 'Heat pump (outdoor unit)', de: 'Wärmepumpe (Außeneinheit)' },
    w: 110,
    h: 80,
    ports: [p('out', 'right', 0.3), p('in', 'right', 0.7)],
    draw: (w, h) => (
      <>
        <rect x={1} y={1} width={w - 2} height={h - 2} rx={6} />
        <circle cx={w * 0.4} cy={h / 2} r={h * 0.32} />
        <path d={`M${w * 0.4},${h * 0.2} L${w * 0.4},${h * 0.8} M${w * 0.4 - h * 0.3},${h / 2} L${w * 0.4 + h * 0.3},${h / 2}`} />
      </>
    ),
  },
  pump: {
    name: { en: 'Pump', de: 'Pumpe' },
    w: 40,
    h: 40,
    ports: [p('in', 'left'), p('out', 'right')],
    draw: () => (
      <>
        <circle cx={20} cy={20} r={18} />
        <path d="M12,9 L31,20 L12,31 Z" />
      </>
    ),
  },
  heater: {
    name: { en: 'Electric heater', de: 'Elektro-Heizstab' },
    w: 50,
    h: 40,
    ports: [p('in', 'left'), p('out', 'right')],
    draw: () => (
      <>
        <rect x={1} y={1} width={48} height={38} rx={4} />
        <path d="M8,20 L13,10 L19,30 L25,10 L31,30 L37,10 L42,20" />
      </>
    ),
  },
  valve_3way: {
    name: { en: '3-way valve', de: '3-Wege-Ventil' },
    w: 44,
    h: 44,
    ports: [p('ab', 'left'), p('a', 'right'), p('b', 'bottom')],
    draw: () => <path d="M2,8 L22,22 L2,36 Z M42,8 L22,22 L42,36 Z M8,42 L22,22 L36,42 Z" />,
  },
  buffer_tank: {
    name: { en: 'Buffer tank', de: 'Pufferspeicher' },
    w: 60,
    h: 110,
    ports: [p('l1', 'left', 0.2), p('l2', 'left', 0.8), p('r1', 'right', 0.2), p('r2', 'right', 0.8), p('b', 'bottom')],
    labelInside: true,
    draw: (w, h) => <rect className="accent" x={1} y={1} width={w - 2} height={h - 2} rx={14} />,
  },
  dhw_tank: {
    name: { en: 'Hot-water tank', de: 'Warmwasserspeicher' },
    w: 70,
    h: 130,
    ports: [p('coil_in', 'left', 0.55), p('coil_out', 'left', 0.85), p('hot', 'right', 0.15), p('circ', 'right', 0.5), p('cold', 'right', 0.9)],
    labelInside: true,
    draw: (w, h) => (
      <>
        <rect x={1} y={1} width={w - 2} height={h - 2} rx={16} />
        <path d={`M0,${h * 0.55} L${w * 0.6},${h * 0.6} L${w * 0.2},${h * 0.67} L${w * 0.6},${h * 0.74} L${w * 0.2},${h * 0.8} L0,${h * 0.85}`} />
      </>
    ),
  },
  radiator: {
    name: { en: 'Radiators', de: 'Heizkörper' },
    w: 90,
    h: 50,
    ports: [p('in', 'left', 0.8), p('out', 'right', 0.8)],
    draw: () => (
      <>
        <rect x={1} y={1} width={88} height={48} rx={4} />
        <path d="M18,6 V44 M33,6 V44 M48,6 V44 M63,6 V44 M78,6 V44" />
      </>
    ),
  },
  floor_heating: {
    name: { en: 'Floor heating', de: 'Fußbodenheizung' },
    w: 90,
    h: 40,
    ports: [p('in', 'left', 0.3), p('out', 'left', 0.7)],
    draw: () => (
      <>
        <rect x={1} y={1} width={88} height={38} rx={4} />
        <path d="M2,12 H80 V20 H12 V28 H80" />
      </>
    ),
  },
  expansion_vessel: {
    name: { en: 'Expansion vessel', de: 'Ausdehnungsgefäß' },
    w: 40,
    h: 56,
    ports: [p('p', 'top')],
    draw: () => (
      <>
        <rect x={2} y={8} width={36} height={46} rx={18} />
        <path d="M2,31 H38" />
      </>
    ),
  },
  tap: {
    name: { en: 'Tap', de: 'Zapfstelle' },
    w: 40,
    h: 36,
    ports: [p('in', 'left')],
    draw: () => <path d="M0,18 H28 Q36,18 36,26 V34 M14,18 V8 M8,8 H20" />,
  },
  sensor: {
    name: { en: 'Sensor', de: 'Fühler' },
    w: 26,
    h: 26,
    ports: [p('p', 'bottom')],
    draw: () => (
      <>
        <circle cx={13} cy={13} r={11} />
        <text x={13} y={17.5} textAnchor="middle" fontSize={12}>
          T
        </text>
      </>
    ),
  },
}
