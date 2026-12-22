# Collections

A collection is a folder of diagrams under `collections/`. The app shows each collection in its library. A new folder with the three kinds of files below makes a new collection. No code change is necessary.

## Files

| File | Contents |
|---|---|
| `collection.json` | Title, description and filters of the collection |
| `index.json` | One entry for each diagram |
| `<id>.json` | One diagram, in the [diagram format](diagram-format.md) |

## collection.json

```json
{
  "title": { "en": "Heating hydraulics", "de": "Heizungshydraulik" },
  "description": { "en": "Common heating setups.", "de": "Übliche Heizungsanlagen." },
  "facets": [
    {
      "key": "source",
      "label": { "en": "Heat source", "de": "Wärmeerzeuger" },
      "values": { "hp-air": { "en": "Air heat pump", "de": "Luftwärmepumpe" } }
    }
  ]
}
```

A facet is a filter. A facet with a `slot` (`left`, `middle`, `right` or `bottom`) and values with an `icon` also draws the small picture of each entry. The icon names are in `src/Fingerprint.tsx`. A value can have a `short` name (`en`, `de`) of up to about 14 characters for the narrow row on a phone. These facets are also the places that a person can swap in Explore. `question` (optional) is what the app asks about the place. `parts` lists the ids of the parts that belong to a place, so a tap on such a part offers the swap. `start` (optional) is the id of the entry that the app shows first.

Explore never builds a combination. Each choice leads to an entry of the collection. It names every other place that changes.

Put the most important facet first. Explore keeps earlier facets when it must change one. The library uses the first facet as headings of the list. `key` is a field name in the index entries. `values` gives a label for each value of that field. The library shows the first facet as a row of chips and the other facets in the Filters sheet.

## index.json

```json
[
  {
    "id": "hp-air--direct--rad--tank-3way",
    "file": "hp-air--direct--rad--tank-3way.json",
    "title": { "en": "Heat pump direct to radiators", "de": "Wärmepumpe direkt auf Heizkörper" },
    "summary": { "en": "No buffer.", "de": "Kein Puffer." },
    "tags": ["monoblock", "no-buffer"],
    "source": "hp-air",
    "emitters": ["rad"]
  }
]
```

Each facet key holds one value or a list of values. Search covers the title, the summary, the tags and the facet labels in English and German.

A diagram without its own `tags` gets the tags of its index entry.

These fields are optional:

| Field | Meaning |
|---|---|
| `name` | Short title for the list, where the heading already shows the first facet |
| `guide.status` | `draft`, `checked` or `verified`. A checked guide needs a source with `"drawing": true`. A verified guide also needs `verifiedBy` and `verifiedOn`. |
| `guide.prevalence` | `common`, `occasional` or `rare` |
| `guide.upside`, `guide.downside` | The main reason for it and the main drawback |
| `guide.fitsWhen`, `guide.avoidWhen` | Lists of short texts |
| `guide.sources` | List of `title`, `ref` (optional) and `url` |

## Loading

The app bundles each `collection.json` and `index.json`. It loads a diagram file only when a person opens that diagram or the list of its collection. The test in `src/collections.test.ts` loads every diagram of every collection and checks it against the schema.
