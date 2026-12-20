# AGENTS.md

Rules and a project map for coding agents and human contributors. Read this file before you change code.

## Project

flowscheme is a static web app. It draws interactive system diagrams, explains each part, shows operating modes and shares diagrams as links. There is no backend.

Stack: TypeScript, React, [React Flow](https://reactflow.dev) (`@xyflow/react`), zod, Vite, Vitest, ESLint.

## Commands

| Task | Command |
|---|---|
| Install | `npm ci` |
| Local server | `npm run dev` |
| Lint | `npm run lint` |
| Typecheck | `npm run typecheck` |
| Test | `npm test` |
| Build | `npm run build` |

Run lint, typecheck, test and build before you open a pull request. CI runs the same four steps.

## Project map

| Path | Contents |
|---|---|
| `src/main.tsx` | Entry point |
| `src/App.tsx` | App shell |
| `docs/decisions.md` | Product and technical decisions |
| `.github/workflows/ci.yml` | CI and GitHub Pages deploy |

## Code rules

1. Write the smallest change that fully solves the task.
2. Use what exists first: code in this repo, then the platform, then an installed dependency. Add a dependency only when it replaces much more code than a few lines.
3. Do not add options, abstractions or configuration that no task needs.
4. Validate all data from outside the app (shared links, imported files) with the zod schema.
5. Add a small test for new logic: a branch, a loop, a parser or a codec.
6. Mark a known limit with a comment in this form: `shortcut: <the limit>, <when to upgrade>`.
7. Write comments only to explain why. The code shows what.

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
