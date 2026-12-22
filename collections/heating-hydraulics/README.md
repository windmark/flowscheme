# Heating hydraulics

This collection holds heating setups that installers really build in German one and two family houses. A homeowner can find the setup from a quote here and check if it fits.

## Rules for a setup

1. Add a setup only if a published drawing shows this piping. A manufacturer scheme or an association guide is best. An article without a drawing is not enough.
2. Never invent a source. If no source exists, do not add the setup.
3. Set the right status. Only a person with the right knowledge sets `verified`.

| Status | Meaning |
|---|---|
| `draft` | No opened drawing shows the complete piping. |
| `checked` | The diagram matches a drawing that someone opened. That source has `"drawing": true`. |
| `verified` | A person with the right knowledge checked it. |

## Files

| File | Written by | Contents |
|---|---|---|
| `collection.json` | hand | Title, filters and the picture for each filter value |
| `guides/<id>.json` | hand | Who the setup suits, sources and review status |
| `<id>.json`, `index.json` | generator | Diagrams and the list. Do not edit them by hand. |

An id has four parts: `<source>--<hydraulics>--<emitters>--<dhw>`. `collection.json` lists the values with their meaning. Two kinds of heat emitters are joined with `-`, for example `rad-ufh`.

## Add or change a setup

1. Change or add the function in `scripts/catalog/setups/`. Copy a similar setup and reuse the helpers in `base.py`, `common.py` and `parts.py`.
2. Use the same node id for the same part in every setup, for example `pc1` or `vw1`. The comparison matches parts by id and symbol.
3. Write `guides/<id>.json`. Copy an existing guide for the fields.
4. For a new filter value, add it to `collection.json` with an `icon`. The pictures are in `src/Fingerprint.tsx`.
5. Run `npm run catalog`. It writes the files, finds layout problems, checks that water flows through every part in each mode, and checks the format.
6. Run `python3 scripts/catalog/check.py --png /tmp/setups` and look at the picture.
7. Commit the generator and the generated files together. CI fails if they do not match.

## Verify a setup

Open the setup in the app and check these points:

1. Every loop closes, and each pump pushes in the right direction.
2. Each mode lights the right pipes.
3. No necessary part is missing: safety valve, expansion vessel, minimum flow, mixing valve, floor temperature limiter.
4. The explanations and the walkthrough are correct.
5. The guide is correct: how common it is, main reason, main drawback, when it fits and when it does not.
6. The sources show this hydraulic.

Then change the guide and run `npm run catalog`:

```json
"status": "verified",
"verifiedBy": "Name, role",
"verifiedOn": "2027-01-31"
```

[REVIEW.md](REVIEW.md) lists the open questions. Remove a question when you have answered it.

## Conventions in the diagrams

- Modes: heat pumps use `heat`, `dhw`, `defrost`, and `cool` where cooling applies. Boilers use `heat` and `dhw`. Hybrids add `gas`, solar setups add `solar`. Setups with a wood or pellet fire add `stove-on` or `boiler-on`. The gas boiler with a combi tank adds `heat-solar`.
- Tap water pipes (`hot`, `cold`) carry flow in every mode when hot water is stored, because a tap can open at any time. When nothing is stored, they carry flow only in the mode that heats the water.
- An overflow valve is a marker on a bypass pipe without a mode, because it opens only when room valves close.
- Oil boilers without a mixing valve use the same piping as the `gas-boiler` setups.
