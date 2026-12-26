# AGENTS.md

Rules of this library, for people and AI agents, whatever tools they use. Everything in the repository is in English.

Base: the [KiCad Library Convention](https://klc.kicad.org/) (KLC). The rules below add to it and win where they differ.

## What belongs here

1. **Only what the official library lacks.** If an official footprint fits, the symbol refers to it; no copy. Fits means: the pads match the datasheet and its 3D model file exists. The model file is missing: copy the footprint here, add a model, and refer to the copy (rule **Copies**). If the official library gets a model later, the copy stays: boards use it.
2. **Useful to more than one project.** Otherwise the part belongs in that project's local library.
3. **No categories.** One library, `x12lib`: moving a part between libraries breaks the links in finished projects.
4. **No duplicates.** Parts with the same pins (numbers, names, types) share one symbol, named for all of them with `x`: `AS150UPx-M` for AS150UPB-M and AS150UPW-M. No second symbol, no `extends` copy. The same for footprints, only if pads and body match; otherwise each part has its own. A shared symbol with several footprints has an empty Footprint field and one filter per footprint. Each part keeps its own passport, which names the shared item. A new part repeats a published one: rename that one, by the rules of **Do not break finished projects**.

## Requirements for a part

5. **Name**: the file and the item in it have the same name. `-` inside a part number, `_` between parameters, `x` for a character that does not matter (`1EDCxxx12AH`). No manufacturer if several make it. Only Latin letters, digits and `-_.+`.
6. **Fields as in the official library**, no others. Part numbers, distributor codes and suppliers go into the passport and onto the schematic, not into the symbol: it stays universal.
7. **Type first**: the part type is the first word of the symbol's keywords and of the footprint's tags, and equals `type` in the passport (upper or lower case). The list is `TYPES` in `tools/check.py`; add a missing type there.
8. **Footprint**: origin at the body centre, through-hole parts too (unlike KLC F7.2). Pads match the symbol's pins, except `MP` and unplated holes.
9. **3D model is required**: `${X12LIB_DIR}/x12lib.3dshapes/<name>.step`. A model taken from the official library is copied here too and listed as a source, never linked by `${KICAD10_3DMODEL_DIR}`: that path depends on the KiCad version. The variable and the folder keep their names: boards store the full path.
10. **Copies** of official footprints keep their name and origin, whatever rules **Name** and **Footprint** say, unless a change is explicitly asked for. The passport names the original in `copied_from`. Same name in another library is no conflict: `x12lib:NAME` and `Package_SO:NAME` are different items.
11. **Documents by link only**: datasheets and drawings are not stored, the passport records them.

## Passport

Every part has `sources/<part>/part.toml`, made from [sources/_template/part.toml](sources/_template/part.toml).

12. **Every source used is listed**, one `[[source]]` each: datasheet, drawings, land pattern, pinout file, another library, 3D model, photo, a measured sample. Say what was taken from it, so that any dimension can be traced. At least one is needed.
13. **Working files** (generator specification, pin table, model script), if any, lie next to the passport. They are optional: a part drawn by hand has none.

| Status | Meaning | Set by |
|---|---|---|
| `generated` | Made, not fully compared with its sources | anyone |
| `checked` | Compared with its sources, `check.py` is clean | anyone |
| `proven` | A board with it was built and works | a person only |

## Manual edits

14. **The library file is the truth**, not `sources/`. A file that differs from its sum in the passport was edited by a person: never generate over it.
15. **Changing it afterwards**: a small edit of the file itself. If generating again is simpler, show the difference and ask first.
16. **After an edit** the part is compared again: `--seal` writes the new sums and sets the status back to `generated`.

## Do not break finished projects

17. The name, the numbers and positions of pins and pads, and the origin of a published part do not change. If they must: a new part with a new name, or the maintainer decides.
18. A symbol that others extend (`extends`) is not deleted or renamed.

## Workflow

1. **Pull first**: `git pull --ff-only` before any work on the library. It fails or the working copy has someone's uncommitted changes: tell the person, do not reset or stash them.
2. Put the part's files into the working copy, fill in the passport, run `python3 tools/check.py --seal <part>`, then `python3 tools/check.py` until it reports no errors.
3. A person looks at the part in KiCad and edits it if needed.
4. Commit by the rules below.

## Commits

- **Branch**: `main`, unless told otherwise.
- **Agents** commit only when asked. **Push only after a person agrees** to that push; agreeing to a commit is not agreeing to a push. No tags, no force push.
- **Parts in groups, one commit per session**: all parts added or changed in a working session go together, each complete with its symbol, footprint, model and passport. The body has one line per part. Rules, checker and CI go into separate commits, unless asked otherwise.
- **`check.py` is clean** before every commit.

| Change | Message |
|---|---|
| New part; name only what it has | `Add CH224Q: symbol`, `Add <part>: symbol, footprint and 3D model` |
| Group of parts; one line per part in the body | `Add connectors: AS150UPW-M, XT90PW-M`, `Add 12 power modules` |
| Change of a part | `Fix CH224Q: type of pin 8`; the reason and the source in the body |
| New status | `Mark CH224Q as proven`; the board it was proven on in the body |
| Checker, CI | `Tools: …` |
| Rules, README | `Docs: …` |

A change that breaks finished projects (section above) has a line `Breaking: …` in the body: what changed and which boards to look at.

Merge conflict inside a part's file: take one version whole, do not merge the text.
