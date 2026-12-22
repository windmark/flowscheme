# Decisions

This file records the product and technical decisions for flowscheme. Add a line when a decision changes.

## Product

- flowscheme is an open-source community tool under the MIT license.
- The first target users are forum helpers. They explain heating systems of other people in forums.
- The symbol library and examples are for heating systems. The data format and the code do not depend on heating.
- Parts are plain boxes with a label, because most readers do not know DIN symbols.
- Parts have plain names, for example Heating pump and not PC1. The text of the part has the code, for people who compare it with a drawing.
- The UI and diagram texts are in English and German.
- There are no accounts and no public gallery. Only people with the link can see a shared diagram.
- Each diagram shows a disclaimer: a user made it and nobody checked it.

## First version

The first version contains:

1. A viewer: pan, zoom, tap a part, pipe or fitting to read its explanation.
2. Operating modes: inactive pipes are dim, active pipes show animated flow.
3. An editor that works on a phone: add symbols, connect pipes, add bends, edit texts and modes.
4. Sharing: a link that contains the full diagram.

Later additions: walkthroughs (added), image export (added), more symbols, templates and a forum embed.

- A frame does not use React Flow parent nodes. When a frame moves, the parts and pipe bends inside it at the start of the drag move with it. Positions stay absolute, so the file format does not change.
- Collections are folders in the repository. The app bundles their index and loads each diagram file when it opens. A diagram from a collection is read only, like a shared diagram. Edit a copy makes it the saved diagram. Shared collections and user-made collections come later.
- The app starts with Explore: a diagram from the collection and its four places. It then starts with what was on screen last. The library stays as the second way in.
- A person changes a setup with four plain questions and not with tiles, because the tiles looked like labels. The diagram stays in view and changes with each answer. All answers to one question start from the same setup, so a second try does not build on the first. One trial is one step for the Back button.
- Each page has a real path, not a fragment, so links look normal and can have a preview. GitHub Pages serves files only, so `scripts/pages.mjs` writes one file for each path. A share link keeps the diagram in the fragment, because the server must not receive it.
- A comparison on a wide screen shows each setup in its own layout. Shared places pushed pipes behind parts, which showed wrong piping. A phone computes all places, so there the setups share them.
- A phone in portrait shows each diagram from top to bottom. The whole diagram fits, and only the largest ones scroll. The app computes this view. Files, links, images and the editor keep the wide diagram.
- A phone keeps a slim header, so people see where they are. The modes sit in a button at the bottom right, near the thumb.
- A phone has no panel in view mode, because the diagram needs the space. A small card over the canvas explains one thing at a time. It never makes the canvas smaller. The About sheet holds the guide, the sources and the legend.
- A diagram has one walkthrough. A step lists parts, and the app highlights the pipes between them. This keeps step editing simple on a phone.

## Technical

- The app is static and runs on GitHub Pages. All editing happens in the browser.
- React Flow renders the diagram. The diagram document uses React Flow nodes and edges. Our own fields are in `data`.
- A zod schema defines the diagram document. The same schema validates shared links and imported files.
- A share link contains the compressed diagram in the URL fragment. The server never receives the diagram. A link can be some thousand characters long.
- The fragment starts with a format prefix (`#d=1.`). A later short-link store can use a different prefix, and old links continue to work.
- The app routes pipes with its own code in `src/diagram/avoid.ts`. It finds the shortest right-angle path with few bends on a grid around the parts. Then it moves apart pipes that share a line. libavoid does the same and more, but it is LGPL and a 500 KB WASM file. Our diagrams have fewer than 50 parts, so a simple grid search is fast enough.
- A comparison merges the layouts into one diagram. Each shared part gets one place, so it stays still when the view changes between layouts. Parts that only some layouts have keep their offset from the nearest shared part. Pipes whose ends moved get `route: "auto"`.
- A comparison shows one setup at a time. Shared parts keep their place and fade, so the changes stand out. Setups with less than 60 % of their parts in common keep their own layouts instead. A table puts the setups next to each other in words. An overlay of all setups was too cluttered.
- AI import is not in the app. A published JSON Schema lets any language model write a diagram.
