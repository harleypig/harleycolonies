# Client-side-only tracking pack

A packwiz pack used **only as a tracking store** for the client-side-only
catalogue. It is never built, exported or published, and nobody installs
it. packwiz is here to fetch and record each project's metadata, nothing
more.

The wiki page `pages/client-side-mods.md` is generated from this directory.
Edit the sources here, then regenerate; never edit the page.

## What lives here

| File | Kept by | Holds |
| --- | --- | --- |
| `pack.toml`, `index.toml` | packwiz | The pack's declared versions (Minecraft 1.21.1, NeoForge) and its index |
| `mods/*.pw.toml`, `resourcepacks/*.pw.toml` | packwiz | One file per tracked project |
| `catalogue.yaml` | hand | How tracked entries are grouped on the page, per-entry notes, and the entries packwiz could not resolve |
| `header.md`, `footer.md` | hand | Prose before and after the catalogue: launcher setup, Baritone, known issues, the last installed set |
| `.packwizignore` | hand | Keeps the hand-kept files out of packwiz's index |

Only text files are tracked. Jars and zips stay ignored, so a binary
dropped in here is never committed.

## Adding an entry

From this directory:

```bash
packwiz modrinth add <slug-or-search>     # or: packwiz curseforge add ...
```

Decline packwiz's offer to add dependencies: the catalogue lists what is
installed by choice, not what comes along with it. Then put the new entry's
file name (without `.pw.toml`) into a group in `catalogue.yaml`. An entry no
group names is still listed, under *Not yet grouped*.

An entry packwiz cannot match to exactly one project goes under
`unresolved:` in `catalogue.yaml` with its reason, never guessed.

## Regenerating the page

From the repository root:

```bash
./bin/modpack-manager wiki client-side
```

It writes `pages/client-side-mods.md` and nothing else.
