# flowscheme

> **Disclaimer:** This project is vibe coded and just for fun. I do have long experience in software engineering.

flowscheme is a web tool to draw interactive system diagrams and share them with a link. Each part and pipe in a diagram has its own explanation. Operating modes show which pipes carry flow at a given time.

The first use case is heating systems, for example a heat pump with a buffer tank and a hot-water tank. The data format does not depend on heating.

## Status

Early development. See [docs/decisions.md](docs/decisions.md) for the scope of the first version.

## Develop

You need Node.js 22.

```sh
npm ci
npm run dev        # start a local server
npm run lint       # ESLint
npm run typecheck  # TypeScript
npm test           # Vitest
npm run build      # production build in dist/
```

CI runs lint, typecheck, test and build on each pull request. A push to `main` deploys `dist/` to GitHub Pages.

## Use

Open the app. Tap a part, pipe or fitting to read its explanation. Tap a mode, for example Heating, to dim the pipes that carry no flow in that mode. The `DE`/`EN` button changes the language.

## Documentation

- [AGENTS.md](AGENTS.md): project map and rules for contributors and coding agents.
- [docs/diagram-format.md](docs/diagram-format.md): the JSON format of a diagram.
- [docs/decisions.md](docs/decisions.md): product and technical decisions.

## License

[MIT](LICENSE)
