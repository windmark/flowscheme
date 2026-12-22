# Diagram format

A diagram is one JSON document. The zod schema in `src/diagram/schema.ts` defines it. The app publishes the same schema as JSON Schema at [`/diagram.schema.json`](../public/diagram.schema.json).

The document uses the node and edge format of React Flow. Our own fields are in `data`.

## Example

```json
{
  "version": 1,
  "title": { "en": "Pump loop", "de": "Pumpenkreis" },
  "modes": [{ "id": "heat", "name": { "en": "Heating", "de": "Heizen" } }],
  "nodes": [
    { "id": "buffer", "position": { "x": 0, "y": 0 }, "data": { "symbol": "buffer_tank", "label": { "en": "Buffer" } } },
    { "id": "pc1", "position": { "x": 120, "y": 2 }, "data": { "symbol": "pump", "explanation": { "en": "Moves water to the radiators." } } }
  ],
  "edges": [
    {
      "id": "flow1",
      "source": "buffer", "sourceHandle": "r1",
      "target": "pc1", "targetHandle": "in",
      "data": { "kind": "flow", "modes": ["heat"], "markers": [{ "id": "m1", "t": 0.5, "label": "1", "name": { "en": "Ball valve" } }] }
    }
  ]
}
```

The full example is [`src/examples/heat-pump.json`](../src/examples/heat-pump.json).

## Fields

| Field | Meaning |
|---|---|
| `version` | Always `1`. |
| `title` | Diagram title. |
| `modes[]` | Operating modes. Each mode has an `id`, a `name` and a `description`. |
| `nodes[]` | Parts of the system. `data.symbol` sets the size and the ports. `position` is the top-left corner. |
| `nodes[].data.label`, `detail` | First and second line of text in the box. |
| `nodes[].width`, `height` | Size. Only the `frame` and `box` symbols use it. |
| `edges[]` | Pipes between two ports. `sourceHandle` and `targetHandle` are port ids. |
| `edges[].data.kind` | Pipe type. It sets the colour. |
| `edges[].data.modes` | Ids of the modes in which the pipe carries flow. An empty list shows the pipe as inactive in every mode. |
| `edges[].data.points` | Bends as `[x, y]` pairs, in order from source to target. |
| `edges[].data.route` | `auto` makes the app draw the bends around all parts. The app then ignores `points`. Leave it out to keep `points`. |
| `edges[].data.markers[]` | Fittings on the pipe, for example valves. `t` is the position from 0 (source) to 1 (target). |
| `tags[]` | Search words for the library, in any language. |
| `walkthrough[]` | Steps of a guided tour. Each step has a `text`, an optional `mode` and a `focus` list of ids to highlight. |

All texts are objects with `en` and `de`. When one language is missing, the app shows the other one.

Ids must be unique across nodes, edges and modes. An edge must refer to existing nodes and modes. A step must refer to existing modes and ids.

A step highlights the ids in `focus`. It also highlights each pipe between two listed parts, and the ends and fittings of each highlighted pipe. So a list of parts is usually enough.

## Symbols and ports

| Symbol | Ports |
|---|---|
| `frame` | none (a dashed box around a group of parts) |
| `box` | `t`, `r`, `b`, `l` |
| `heat_pump` | `out`, `in` |
| `pump` | `in`, `out` |
| `heater` | `in`, `out` |
| `valve_3way` | `ab` (common), `a`, `b` |
| `mixing_valve` | `hot`, `cold` (inlets), `mix` (outlet) |
| `heat_exchanger` | `a1`, `a2` (one side), `b1`, `b2` (other side) |
| `separator` | `l1`, `l2`, `r1`, `r2` |
| `dhw_tank_2coil` | `coil_in`, `coil_out` (upper coil), `solar_in`, `solar_out` (lower coil), `hot`, `circ`, `cold` |
| `combi_tank` | `l1` to `l4` (left, top to bottom), `r1` to `r4` (right, top to bottom), `b1`, `b2` (bottom) |
| `solar_collector` | `out`, `in` |
| `buffer_tank` | `l1`, `l2`, `r1`, `r2`, `b` |
| `dhw_tank` | `coil_in`, `coil_out`, `hot`, `circ`, `cold` |
| `radiator` | `in`, `out` |
| `floor_heating` | `in`, `out` |
| `expansion_vessel` | `p` |
| `tap` | `in` |
| `sensor` | `p` |
| `junction` | `t`, `r`, `b`, `l` (a dot where pipes join, all ports at the centre) |

`src/symbols.ts` defines the size of each symbol and the position of each port. All symbols show as a rounded box with a label. The buffer tank uses an accent colour. A junction shows as a small dot without a label. Pipes into a junction have no arrowhead, and highlighting passes through it.

## Pipe kinds

`flow`, `return`, `dhw` (hot drinking water), `cold` (cold drinking water), `circulation`, `refrigerant`, `other`.

## Write a diagram with a language model

Give a language model the JSON Schema and a description of the system, for example a quote from an installer. Use a prompt like this:

```text
Write a flowscheme diagram as JSON. It must be valid against this JSON Schema: <paste diagram.schema.json>.
Use only the listed symbols and port ids. Write every text in English and German.
Give each part, pipe and fitting a short explanation for a homeowner.
Add one mode for each operating state and list the active modes on each pipe.
Add a walkthrough of 4 to 8 steps that explains the system from the heat source to the taps.
The system: <describe the system>
```

Check the result in the app. The app rejects a document that does not match the schema.
