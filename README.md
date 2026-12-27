# x12lib

KiCad component library: symbols, footprints and 3D models. It holds only what the official KiCad library does not have.

Requires **KiCad 10** or newer: symbols are stored as a folder, one file per symbol.

## Installation

1. Clone the repository.
2. KiCad → Preferences → Configure Paths: add `X12LIB_DIR` = full path to the repository folder.
3. Preferences → Manage Symbol Libraries, Global tab: new row, Nickname `x12lib`, Library Path `${X12LIB_DIR}/x12lib.kicad_symdir`.
4. Preferences → Manage Footprint Libraries, Global tab: new row, Nickname `x12lib`, Library Path `${X12LIB_DIR}/x12lib.pretty`.

Keep the nickname `x12lib`: schematics and boards find parts by it (`x12lib:<name>`).

## Structure

| Path | Content |
|---|---|
| `x12lib.kicad_symdir/` | Symbols, `<name>.kicad_sym` |
| `x12lib.pretty/` | Footprints, `<name>.kicad_mod` |
| `x12lib.3dshapes/` | 3D models, `<name>.step` |
| `sources/<part>/` | Passport `part.toml` and the files the part was made from |
| `tools/check.py` | Library checker |

There are no categories: find parts by name, description and keywords. The first keyword is always the part type: `connector`, `ldo`, `mosfet`…

## Manual editing

Edit symbols and footprints right in KiCad; nothing has to be marked. The checker sees that a file differs from the sum in its passport, so an edit is never silently overwritten. Then:

```sh
python3 tools/check.py                # check the library (Python 3.11+)
python3 tools/check.py --doubts       # what is not confirmed about the parts; add a part name for one
python3 tools/check.py --seal <part>  # accept the edit: write the new sums into the passport
```

Rules for parts and for working on them: [AGENTS.md](AGENTS.md).
