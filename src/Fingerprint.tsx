import type { ReactNode } from 'react'
import { facetIcons, type Collection, type Entry } from './collections'

/** Paths in a 24 × 24 box, drawn with a 1.6 stroke. */
const GLYPHS: Record<string, string> = {
  air: 'M3 5h18v14H3Z M12 8.5a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0-7 M12 8.5v7 M8.5 12h7',
  split: 'M2 5h12v14H2Z M8 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6 M17 9h5 M17 15h5',
  exhaust: 'M4 8h9a3 3 0 1 0-3-3 M4 12h14a3 3 0 1 1-3 3 M4 16h6',
  ground: 'M2 8h20 M8 8v11a4 3 0 0 0 8 0V8',
  water: 'M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11Z',
  flame: 'M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 2.500-6.500c1.500 1 2 2 2 3.500c1.500-2 2-5 1.500-8Z',
  hybrid: 'M1.500 6h10v12h-10Z M6.500 9.500a2.500 2.500 0 1 0 0 5a2.500 2.500 0 1 0 0-5 M18.500 6c.6 2.600 4 4 4 7.500a4 4 0 0 1-8 0c0-2 1.200-2.800 1.600-4.300c1 .7 1.400 1.300 1.400 2.300c1-1.300 1.300-3.300 1-5.500Z',
  wood: 'M4 8h13a3.500 3.500 0 0 1 0 8H4a3.500 3.500 0 0 1 0-8a3.500 3.500 0 0 1 0 8 M9 8l3-3',
  stove: 'M6 3h12v15H6Z M8 21v-3 M16 21v-3 M9 6h6v7H9Z M12 7.500c1.500 1.500 1.500 4 0 4c-1.500 0-1.500-2.500 0-4',
  network: 'M3 20V9l5-4l5 4v11Z M13 12h8v8h-8 M3 20h18',
  sun: 'M12 7.500a4.500 4.500 0 1 0 0 9a4.500 4.500 0 1 0 0-9 M12 2v2.500 M12 19.500V22 M2 12h2.500 M19.500 12H22 M5 5l1.700 1.700 M17.300 17.300L19 19 M19 5l-1.700 1.700 M5 19l1.700-1.700',
  radiator: 'M4 6v12 M8 6v12 M12 6v12 M16 6v12 M20 6v12 M4 8h16 M4 16h16',
  floor: 'M3 6h15a3 3 0 0 1 0 6H6a3 3 0 0 0 0 6h15',
}

const Glyph = ({ name, x, y, size = 24 }: { name: string; x: number; y: number; size?: number }) =>
  GLYPHS[name] ? <path className="fp-ink" d={GLYPHS[name]} transform={`translate(${x - size / 2} ${y - size / 2}) scale(${size / 24})`} /> : null

const F = (d: string) => <path className="fp-flow" d={d} />
const R = (d: string) => <path className="fp-ret" d={d} />
const Tank = ({ x, y, w = 14, h }: { x: number; y: number; w?: number; h: number }) => <rect className="fp-tank" x={x} y={y} width={w} height={h} rx="3" />
const Ink = ({ d }: { d: string }) => <path className="fp-ink" d={d} />

/** What sits between the heat source and the rooms. The flow line is at y = 20 and the return line at y = 36, from x = 36 to x = 92. */
const MIDDLE: Record<string, ReactNode> = {
  direct: <>{F('M36 20H92')}{R('M36 36H92')}</>,
  cooling: <>{F('M36 20H92')}{R('M36 36H92')}<Tank x={44} y={11} w={14} h={34} /><circle className="fp-sep" cx={76} cy={28} r={10} /><Ink d="M76 21.500v13 M70.500 25l11 6 M70.500 31l11-6" /></>,
  overflow: <>{F('M36 20H92M64 20V24')}{R('M36 36H92M64 36V32')}<Ink d="M60 24h8l-8 8h8Z" /></>,
  'series-return': <>{F('M36 20H92')}{R('M36 36H92')}<Tank x={54} y={29} w={20} h={14} /></>,
  'series-flow': <>{F('M36 20H92')}{R('M36 36H92')}<Tank x={54} y={12} w={20} h={16} /></>,
  'two-pipe': <>{F('M36 14H92M64 14V20')}{R('M36 42H92M64 42V36')}<Tank x={57} y={19} h={18} /></>,
  parallel: <>{F('M36 20H92')}{R('M36 36H92')}<Tank x={56} y={11} w={16} h={34} /></>,
  separator: <>{F('M36 20H92')}{R('M36 36H92')}<rect className="fp-sep" x={61} y={11} width={6} height={34} rx="3" /></>,
  exchanger: <>{F('M36 20H92')}{R('M36 36H92')}<rect className="fp-sep" x={54} y={12} width={20} height={32} /><Ink d="M54 44L74 12" /></>,
  'two-sources': <>{F('M36 20H92M64 45V20')}{R('M36 36H92M72 45V36')}<circle className="fp-sep" cx={64} cy={46} r={10} /><Glyph name="flame" x={64} y={45.5} size={14} /></>,
  mixer: <>{F('M36 20H92')}{R('M36 36H92M64 26V36')}<Ink d="M57 15v10l14-10v10Z M60 27h8l-4-7Z" /></>,
  combi: <>{F('M36 20H92')}{R('M36 36H92')}<Tank x={52} y={11} w={24} h={34} /><Ink d="M52 22h24" /></>,
}

/** How hot water is made. A line up to the pipes shows that the main system feeds it. */
const BOTTOM: Record<string, ReactNode> = {
  tank: <>{F('M42 20V60H52')}<rect className="fp-hot" x={52} y={52} width={26} height={22} rx="4" /><Ink d={`M78 66h22v5`} /></>,
  'tank-pump': <>{F('M42 20V60H52')}<rect className="fp-hot" x={52} y={52} width={26} height={22} rx="4" /><circle className="fp-sep" cx={42} cy={49} r={6} /><Ink d="M39.500 51.500l2.500-5l2.500 5Z M78 66h22v5" /></>,
  'tank-pump-after': <>{F('M88 20V58H78')}<rect className="fp-hot" x={52} y={52} width={26} height={22} rx="4" /><circle className="fp-sep" cx={88} cy={48} r={6} /><Ink d="M85.500 45.500l2.500 5l2.500-5Z M78 69h22v5" /></>,
  'solar-tank': <>{F('M42 20V58H52')}<rect className="fp-hot" x={52} y={52} width={26} height={22} rx="4" /><Ink d="M78 66h22v5" /><Glyph name="sun" x={36} y={71} size={15} />{F('M45 70H52')}</>,
  instant: <>{F('M42 20V66H56')}<Ink d="M56 66l4-6l5 12l5-12l4 6h26v5" /></>,
  'from-tank': <>{F('M64 45V54')}<Ink d="M54 54h20v18h-20Z M54 72l20-18 M74 66h26v5" /></>,
  charging: <>{F('M42 20V60H50')}<rect className="fp-hot" x={62} y={52} width={20} height={22} rx="4" /><Ink d="M50 56h8v14h-8Z M50 70l8-14 M82 66h18v5" /></>,
  'in-tank': <Ink d="M64 45V66H100v5" />,
  'in-tank-solar': <><Ink d="M69 45V66H100v5" /><Glyph name="sun" x={40} y={64} size={17} />{F('M49 64H59V45')}</>,
}

/** What feeds the hot water depends on the middle: a buffer or a house station comes before the tank, and an added heat pump leaves hot water to the boiler. */
const bottomIcon = (middle: string, bottom: string) =>
  bottom === 'tank-pump' && ['parallel', 'exchanger'].includes(middle) ? 'tank-pump-after' : bottom === 'instant' && middle === 'two-sources' ? 'in-tank' : bottom

/** Where each place sits in the picture, as a viewBox. */
const CROP = { left: '0 8 40 40', middle: '34 5 60 46', right: '90 2 38 52', bottom: '26 45 80 38' }

/** A small picture with four fixed places: source left, middle, rooms right, hot water below. The same place always means the same thing. `only` crops it to one place. */
export function Fingerprint({ c, e, className = '', only }: { c: Collection; e: Entry; className?: string; only?: keyof typeof CROP }) {
  const icons = facetIcons(c, e)
  const [left, middle, right, bottom] = [icons.left, icons.middle, icons.right, icons.bottom]
  const show = (place: keyof typeof CROP) => !only || only === place
  return (
    <svg className={`fp ${className}`} viewBox={only ? CROP[only] : '0 0 128 82'} aria-hidden="true">
      {show('bottom') && <g transform="translate(0 3)">{BOTTOM[bottomIcon(middle?.[0] ?? '', bottom?.[0] ?? '')]}</g>}
      {show('middle') && MIDDLE[middle?.[0] ?? '']}
      {show('left') && left?.[0] && <Glyph name={left[0]} x={20} y={28} size={34} />}
      {show('right') && right?.map((g, i) => <Glyph key={g} name={g} x={109} y={right.length > 1 ? 15 + i * 25 : 28} size={right.length > 1 ? 24 : 34} />)}
    </svg>
  )
}
