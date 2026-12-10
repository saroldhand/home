# Home inventory (read-only phone app)

Where everything in the apartment lives: every tub, drawer, shelf and cabinet, and what's in it.

- **Edit** in the Claude page: https://claude.ai/artifact/N9uM6Vsh4UUGodkNzgnozk
- **Read** here, on GitHub Pages: https://saroldhand.github.io/home/ (add it to the home screen)

## How the data gets here

A scheduled Claude task reads the editor's database a few times a day, runs
`tools/build_inventory.py`, and commits `inventory.json` only if something changed.
To sync right away, run the "Sync home inventory" scheduled task, or ask Claude to "sync the home inventory".

Photos stay in Claude and are not copied here.

## NFC tags

Each tag holds `https://saroldhand.github.io/home/#spot-<id>`. Scanning opens that spot here;
"Edit this spot in Claude" opens the same spot in the editor. A tag whose spot doesn't exist yet
offers to set it up.

## Files

- `index.html`: the whole app (search, rooms, spot pages)
- `inventory.json`: the data, written by the sync
- `sw.js`, `manifest.webmanifest`, `icons/`: offline support and home-screen install
- `tools/build_inventory.py`: turns the database export into `inventory.json`
