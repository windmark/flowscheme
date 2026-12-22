# Hydraulic catalog

This folder holds 22 example diagrams of common heating setups. Each file follows [`docs/diagram-format.md`](../../docs/diagram-format.md). `index.json` lists all diagrams with metadata for the library. `collection.json` gives the title and the filter labels. See [`docs/collections.md`](../../docs/collections.md).

## Ids

Each id has four parts, joined by `--`:

```text
<source>--<hydraulics>--<emitters>--<dhw>
```

| Part | Values |
|---|---|
| `source` | `hp-air` (air to water, monoblock), `hp-air-split` (air to water, split), `hp-ground` (brine to water), `hybrid` (heat pump and gas boiler), `gas-combi`, `gas-boiler`, `biomass`, `district` |
| `hydraulics` | `direct`, `direct-overflow`, `buffer-series-return`, `buffer-series-flow`, `buffer-2pipe`, `buffer-parallel`, `separator`, `boiler-series`, `indirect` |
| `emitters` | `rad` (radiators), `ufh` (floor heating), `rad-ufh` (both, floor heating mixed) |
| `dhw` | `tank-3way` (tank, diverter valve), `tank-pump` (tank, charging pump), `instant` (combi boiler), `fresh-water-station`, `dhw-heat-pump` (separate hot-water heat pump) |

The file name is `<id>.json`.

## index.json

Each entry has these fields:

| Field | Meaning |
|---|---|
| `id`, `file` | Id and file name |
| `title`, `summary` | Texts in English and German |
| `source`, `hydraulics`, `emitters`, `dhw` | The four id parts as separate fields. `emitters` is a list. |
| `tags` | Search words in English and German, for example `Trennpuffer` or `Kombitherme` |

## Conventions in the diagrams

- Modes: heat pumps use `heat`, `dhw`, `defrost`, and `cool` where cooling applies. Gas, biomass and district heating use `heat` and `dhw`. Hybrids add `gas`.
- Drinking water pipes (`hot`, `cold`) carry flow in every mode, because a tap can open at any time.
- The app has no mixing valve symbol. A mixed circuit uses a junction `jmix` with a "Mixing valve" marker just before it, and a bypass pipe from the return junction `jby`.
- Oil boilers use the same piping as the `gas-boiler` diagrams. Their tags say `oil (same piping)`.

## Known gaps

These setups are common but need symbols that the app does not have yet:

| Setup | Missing symbol |
|---|---|
| Solar thermal for hot water or heating support | Solar collector, tank with two coils |
| Combi store (tank in tank, or buffer with a hot-water coil) | Tank with zones or an internal coil |
| PV surplus heater in the tank | Heating rod on a tank |
| Mixed circuits drawn as real 3-way mixers | Mixing valve with a free port orientation |
| Wood stove with a water jacket | Stove |

## Change a setup

The files `<id>.json` and `index.json` are generated. Do not edit them by hand.

1. Change the setup in `scripts/catalog/setups/`.
2. Run `npm run catalog`. It writes the files, finds overlapping parts and pipes that cross a part, and checks the format.
3. Run `python3 scripts/catalog/check.py --png /tmp/setups` and look at the picture of the setup.
4. Commit the generator and the generated files together. CI fails if they do not match.
