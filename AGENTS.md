# AGENTS.md

Rules and a project map for coding agents and human contributors. Read this file before you change code.

## Project

flowscheme is a static web app. It draws interactive system diagrams, explains each part, shows operating modes and shares diagrams as links. There is no backend.

Stack: TypeScript, React, [React Flow](https://reactflow.dev) (`@xyflow/react`), zod, html-to-image, Vite, Vitest, ESLint.

## Commands

| Task | Command |
|---|---|
| Install | `npm ci` |
| Local server | `npm run dev` |
| Lint | `npm run lint` |
| Typecheck | `npm run typecheck` |
| Test | `npm test` |
| Build | `npm run build` |
| Update JSON Schema | `npm run schema` |
| Write and check the heating collection | `npm run catalog` |
| Draw each setup as a PNG | `python3 scripts/catalog/check.py --png <folder>` |

Run lint, typecheck, test, catalog and build before you open a pull request. CI runs the same five steps. It fails if the heating collection differs from the output of its generator.

## Project map

| Path | Contents |
|---|---|
| `src/main.tsx` | Entry point |
| `src/App.tsx` | App shell, state, autosave, import and export |
| `src/flow.tsx` | React Flow node and edge components |
| `src/Panel.tsx` | Explanations in view mode: the panel on a wide screen, the card on a phone |
| `src/Editor.tsx` | Edit panel and symbol picker |
| `src/history.ts` | Undo and redo |
| `src/exportImage.ts` | PNG export with title and legend |
| `src/symbols.ts` | Symbol names, sizes and ports |
| `src/i18n.ts` | UI texts in English and German |
| `src/route.ts` | The URL of each page |
| `scripts/pages.mjs` | Writes one HTML file for each URL after the build |
| `src/Menu.tsx` | The ⋯ menu: tiles, rows, and settings |
| `src/app.css` | All styles. Colours use `light-dark()`, so light and dark mode follow the system or the choice in the menu (`src/Theme.tsx`). |
| `src/diagram/schema.ts` | zod schema of the diagram document |
| `src/diagram/geometry.ts` | Pipe path helpers |
| `src/diagram/focus.ts` | Which elements stay bright when something is selected |
| `src/diagram/frames.ts` | What a frame carries when it moves |
| `src/diagram/route.ts` | Port positions and simple right-angle bends |
| `src/diagram/avoid.ts` | Pipe routing around parts, for pipes with `route: "auto"` |
| `src/diagram/tall.ts` | Turns a wide diagram into a tall one for phones. It changes the view only, never the document. |
| `src/TallView.tsx` | Fits a tall diagram on the screen and keeps the selected part above the card |
| `src/diagram/share.ts` | Share links: the compressed diagram in the URL fragment |
| `src/Library.tsx` | Library screens: collections, search, filters, previews, compare picks |
| `src/Explore.tsx`, `src/explore.ts` | Explore: swap one place of a setup and see what changed |
| `src/Fingerprint.tsx` | The small picture of an entry, with fixed places for source, middle, rooms and hot water |
| `src/EntryInfo.tsx` | Guide of an entry: fits when, sources, review status |
| `src/Compare.tsx` | The comparison in words: the card on a phone and the table |
| `src/diagram/merge.ts` | Merges 2 or 3 layouts into one diagram: matching, places, pipes to route again, what sets each layout apart |
| `src/collections.ts` | Loads collections from `collections/`, with search and filters |
| `src/diagram/thumb.ts` | Small preview paths of a diagram |
| `collections/` | Collections of diagrams. See `docs/collections.md`. |
| `scripts/catalog/` | Python generator of `collections/heating-hydraulics/`. Do not edit the diagram files there by hand. See `collections/heating-hydraulics/README.md`. |
| `scripts/catalog/setups/` | The setups, one file for each kind of heat source |
| `scripts/catalog/base.py`, `common.py`, `parts.py` | Building blocks and standard texts that the setups share |
| `src/examples/heat-pump.json` | Example diagram and acceptance test |
| `src/examples/index.ts` | Parsed example and its version, to offer updates of saved copies |
| `public/diagram.schema.json` | Generated JSON Schema. Run `npm run schema` after a schema change. |
| `docs/diagram-format.md` | Diagram format reference |
| `docs/collections.md` | Collection folder format |
| `docs/decisions.md` | Product and technical decisions |
| `.github/workflows/ci.yml` | CI and GitHub Pages deploy |

## Code rules

1. Write the smallest change that fully solves the task.
2. Use what exists first: code in this repo, then the platform, then an installed dependency. Add a dependency only when it replaces much more code than a few lines.
3. Do not add options, abstractions or configuration that no task needs.
4. Validate all data from outside the app (shared links, imported files) with the zod schema.
5. Put a new symbol in `src/symbols.ts` and `SYMBOL_IDS`. Then run `npm run schema` and update `docs/diagram-format.md`.
6. Add a small test for new logic: a branch, a loop, a parser or a codec.
7. Mark a known limit with a comment in this form: `shortcut: <the limit>, <when to upgrade>`.
8. Write comments only to explain why. The code shows what.
9. Put pipe styles that must appear in the PNG export inline. html-to-image does not copy CSS class styles of SVG paths.

## Rules for technical content

- Do not state a technical fact in a setup or guide without a source. Add only URLs that you opened.
- Never set a guide to `verified`. Only a person does that.
- Write open doubts into `collections/heating-hydraulics/REVIEW.md`.

## Writing rules

Write documentation, UI text and commit messages in plain English with these rules:

- Use short sentences. Use a maximum of 20 words for an instruction and 25 words for a description.
- Use the active voice.
- Write one instruction in each sentence.
- Do not use semicolons.
- Use one term for one thing. Do not change between synonyms.
- Use a list for 3 or more steps.

UI text exists in English and German.

## Git rules

- Do not commit to `main`. Make a branch with the name `type/short-description`, for example `fix/pipe-hit-area`.
- Make small commits. Each commit contains one logical change and leaves the build green.
- Write the commit subject in the imperative mood, with a capital letter and no period. Do not use prefixes or trailers.
- Open a pull request. Keep the description short: what changed and why.
- Do not commit secrets.
