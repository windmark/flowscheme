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
npm run catalog    # write and check the heating collection (needs Python 3)
```

CI runs all these checks on each pull request. A push to `main` deploys `dist/` to GitHub Pages.

## Use

Open the app. Tap a part, pipe or fitting to read its explanation. The app dims everything that is not connected to it. Tap an empty area to show all again.

Tap **▶ Walkthrough** for a guided tour, if the diagram has one. Each step selects a mode, highlights the parts it talks about and zooms to them. Use **Back** and **Next** to move between steps.

On a phone, tap the bar above the panel to collapse it to one line. A tap on a part or a mode opens it again. Tap a mode, for example Heating, to dim the pipes that carry no flow in that mode. The `DE`/`EN` button changes the language.

Tap **Edit** to change the diagram. In edit mode you can:

1. Add a part with **+ Part**.
2. Drag a part to move it. Drag a frame by its label to move it with everything inside it.
3. Draw a pipe: tap a port, then tap a second port. The new pipe goes around the parts. It follows when you move a part.
4. Tap a pipe and then **+** to add a bend. Drag a bend to move it. Double-tap a bend to remove it. A pipe with your own bends no longer follows the parts.
5. Add a **Junction** where two pipes join. Connect each pipe to the dot.
6. Edit labels, explanations, pipe types, modes and fittings in the panel.
7. Tap **Tidy pipes** to route all pipes around the parts again.
8. Add tags in the panel when nothing is selected. Type a tag and press Enter. Tags help to find a diagram in the library.
9. Write the walkthrough at the bottom of the panel. For each step, write a text, select a mode and tap the parts to highlight.

Texts exist in English and German. The panel edits the texts of the current language.

The app saves the diagram in your browser. When a saved copy of the example is older than the current example, the panel offers to load the new one. The **⋯** menu can start a new diagram, load the example, save the diagram as an image, and load it from a file or save it to a file (JSON).

**Image** in the **⋯** menu makes a PNG of the whole diagram with its title and legend. It uses the current theme and mode. Select a mode first to save, for example, only the heating view.

**Share** in the **⋯** menu makes a link that contains the full diagram. The diagram does not go to a server. A person who opens the link sees the diagram and can tap **Edit a copy**.

## Library

Tap the library button at the top left. The library shows:

- The collections in the repository, for example common heating setups.
- The diagram saved in your browser.

Open a collection to search it in English or German and to filter it. The small picture on each card has fixed places: heat source on the left, rooms on the right, hot water below. Between them you see what sits in between, for example a buffer.

Each setup tells when it fits, when to think twice and which documents it is based on. **Not verified** means that no heating professional checked it yet.

 Tap a diagram to open it. Use **‹ ›** to go to the next diagram of the list. A diagram from a collection is read only. Tap **Edit a copy** to make it your own.

### Compare layouts

1. In a collection, tap **+** on 2 or 3 diagrams. Each one gets a letter: A, B or C.
2. Tap **Compare** in the bar at the bottom.
3. Read the overlay. Shared parts show once. Dotted lines and letters mark what only some layouts have.
4. Tap **Layout A**, **B** or **C** to fade out what that layout does not have.
5. Tap **Side by side** to see each layout on its own, at the same scale.

The panel lists what differs. Tap an item to highlight it.

[docs/collections.md](docs/collections.md) tells how to add a collection.

## Documentation

- [AGENTS.md](AGENTS.md): project map and rules for contributors and coding agents.
- [docs/diagram-format.md](docs/diagram-format.md): the JSON format of a diagram.
- [docs/decisions.md](docs/decisions.md): product and technical decisions.

## License

[MIT](LICENSE)
