import { z } from 'zod'

export const SYMBOL_IDS = [
  'frame',
  'box',
  'heat_pump',
  'pump',
  'heater',
  'valve_3way',
  'mixing_valve',
  'heat_exchanger',
  'separator',
  'buffer_tank',
  'dhw_tank',
  'dhw_tank_2coil',
  'combi_tank',
  'solar_collector',
  'radiator',
  'floor_heating',
  'expansion_vessel',
  'tap',
  'sensor',
  'junction',
] as const

export const PIPE_KINDS = ['flow', 'return', 'dhw', 'cold', 'circulation', 'refrigerant', 'other'] as const

const Text = z
  .object({ en: z.string().optional(), de: z.string().optional() })
  .describe('Text in English and German. A missing language falls back to the other one.')
const Id = z.string().min(1)

const DiagramNode = z.object({
  id: Id,
  type: z.literal('component').default('component'),
  position: z.object({ x: z.number(), y: z.number() }),
  width: z.number().positive().optional().describe('Only for resizable symbols: frame and box.'),
  height: z.number().positive().optional(),
  data: z.object({
    symbol: z.enum(SYMBOL_IDS),
    label: Text.default({}),
    detail: Text.default({}).describe('Second line in the box, for example a model or a volume.'),
    explanation: Text.default({}),
  }),
})

const Marker = z.object({
  id: Id,
  t: z.number().min(0).max(1).describe('Position along the pipe, from 0 (source) to 1 (target).'),
  label: z.string().max(4).describe('Short text in the circle, usually a number.'),
  name: Text.default({}),
  explanation: Text.default({}),
})

const DiagramEdge = z.object({
  id: Id,
  type: z.literal('pipe').default('pipe'),
  source: Id,
  target: Id,
  sourceHandle: z.string().nullish().describe('Port id on the source symbol.'),
  targetHandle: z.string().nullish().describe('Port id on the target symbol.'),
  data: z
    .object({
      kind: z.enum(PIPE_KINDS).default('flow'),
      modes: z.array(Id).default([]).describe('Ids of the modes in which this pipe carries flow.'),
      points: z
        .array(z.tuple([z.number(), z.number()]))
        .default([])
        .describe('Bends between source and target, in diagram coordinates.'),
      route: z
        .enum(['auto'])
        .optional()
        .describe('auto: the app draws the bends around all parts and ignores points. Leave out to keep the points.'),
      label: Text.default({}),
      explanation: Text.default({}),
      markers: z.array(Marker).default([]).describe('Fittings on the pipe, for example valves.'),
    })
    .prefault({}),
})

const Mode = z.object({ id: Id, name: Text, description: Text.default({}) })

const Step = z.object({
  text: Text,
  mode: Id.optional().describe('Mode to show during the step.'),
  focus: z
    .array(Id)
    .default([])
    .describe('Ids of parts, pipes or fittings to highlight. Pipes between two listed parts highlight too.'),
})

export const Diagram = z
  .object({
    version: z.literal(1),
    title: Text.default({}),
    modes: z.array(Mode).default([]),
    nodes: z.array(DiagramNode),
    edges: z.array(DiagramEdge),
    walkthrough: z.array(Step).default([]).describe('Steps of a guided tour through the diagram.'),
    tags: z.array(z.string().min(1)).default([]).describe('Search words, for example "parallel buffer" or "Fußbodenheizung".'),
  })
  .superRefine((d, ctx) => {
    const ids = new Set<string>()
    for (const { id } of [...d.nodes, ...d.edges, ...d.modes]) {
      if (ids.has(id)) ctx.addIssue({ code: 'custom', message: `Duplicate id: ${id}` })
      ids.add(id)
    }
    const modes = new Set(d.modes.map((m) => m.id))
    for (const e of d.edges) {
      for (const end of [e.source, e.target]) {
        if (!d.nodes.some((n) => n.id === end)) ctx.addIssue({ code: 'custom', message: `Pipe ${e.id}: unknown node ${end}` })
      }
      for (const m of e.data.modes) {
        if (!modes.has(m)) ctx.addIssue({ code: 'custom', message: `Pipe ${e.id}: unknown mode ${m}` })
      }
    }
    const markers = d.edges.flatMap((e) => e.data.markers.map((m) => m.id))
    d.walkthrough.forEach((s, i) => {
      if (s.mode && !modes.has(s.mode)) ctx.addIssue({ code: 'custom', message: `Step ${i + 1}: unknown mode ${s.mode}` })
      for (const f of s.focus) {
        if (!ids.has(f) && !markers.includes(f)) ctx.addIssue({ code: 'custom', message: `Step ${i + 1}: unknown id ${f}` })
      }
    })
  })

export type Diagram = z.infer<typeof Diagram>
export type DiagramNode = Diagram['nodes'][number]
export type DiagramEdge = Diagram['edges'][number]
export type Text = z.infer<typeof Text>
export type Step = Diagram['walkthrough'][number]
export type SymbolId = (typeof SYMBOL_IDS)[number]
export type PipeKind = (typeof PIPE_KINDS)[number]

/** JSON Schema for people and language models that write diagrams by hand. */
export const jsonSchema = () => z.toJSONSchema(Diagram, { io: 'input' })
