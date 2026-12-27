# AGENTS.md

Rules of this library, for people and AI agents, whatever tools they use. Everything in the repository is in English.

Base: the [KiCad Library Convention](https://klc.kicad.org/) (KLC). The rules below add to it and win where they differ.

## What belongs here

1. **Only what the official library lacks.** If an official footprint fits, the symbol refers to it; no copy. Fits means: the pads match the datasheet and its 3D model file exists. The model file is missing: copy the footprint here, add a model, and refer to the copy (rule **Copies**). If the official library gets a model later, the copy stays: boards use it. The same for symbols: a standard symbol whose pins fit is used as it is, no symbol here; the passport names it in `symbol`, e.g. `Device:C_Small` for a two-pin ceramic capacitor. Where the standard library has a `_Small` version (`C_Small`, `L_Small`, `R_Small`, `D_Small`…), that one is preferred.
2. **Useful to more than one project.** Otherwise the part belongs in that project's local library.
3. **No categories.** One library, `x12lib`: moving a part between libraries breaks the links in finished projects.
4. **No duplicates.** Parts with the same pins (numbers, names, types) share one symbol, named for all of them with `x`: `AS150UPx-M` for AS150UPB-M and AS150UPW-M. No second symbol, no `extends` copy. The same for footprints, only if pads and body match; otherwise each part has its own. A shared symbol with several footprints has an empty Footprint field and one filter per footprint. Each part keeps its own passport, which names the shared item. A new part repeats a published one: rename that one, by the rules of **Do not break finished projects**.

## Requirements for a part

5. **Name**: the file and the item in it have the same name. `-` inside a part number, `_` between parameters, `x` for a character that does not matter (`1EDCxxx12AH`). No manufacturer if several make it. Only Latin letters, digits and `-_.+`.
6. **Fields as in the official library**, no others. Part numbers, distributor codes and suppliers go into the passport and onto the schematic, not into the symbol: it stays universal.
7. **Type first**: the part type is the first word of the symbol's keywords and of the footprint's tags, and equals `type` in the passport (upper or lower case). The list is `TYPES` in `tools/check.py`; add a missing type there.
8. **Symbol layout is symmetric**: the gap above the first pin of a side equals the gap below the last one; the same left and right for pins on the top and bottom. Two pins alone on a side stand at +2.54 and -2.54 mm, not at 0 and -2.54. Pins stay on the 2.54 mm grid. If the gaps cannot be equal, make the body 2.54 mm higher or lower; its centre is then 1.27 mm off the origin, which KLC S3.1 allows up to a body size of 20.32 mm. In a larger symbol a difference of 2.54 mm between the gaps is fine. The side with the most pins sets the height; matching pins (`IN+` and `OUT+`) stand on one line. Not required where pins are grouped by function with gaps between the groups (large ICs, multi-unit symbols).
9. **Symbols are compact**: the body is only as large as its visible pins and their names need.
   - Supply and ground pins may stand on the left and right (unlike KLC S4.2); on the top and bottom only if that makes the symbol smaller or clearer.
   - Hidden pins take no room: hidden NC pins lie on the body outline, at the bottom, and never make it higher.
   - One empty row between groups of pins, none without a reason. The gap to the top and bottom edges is 2.54 mm, more only where names would collide.
   - The width follows from the longest pair of names in a row. Names do not touch each other.
   - A long column is split between both sides before the body grows in height.
   - Reference and value stand right above the body, within its width where they fit, and do not cross pins.
   - A compact layout of an older symbol is kept; only wrong pins are corrected.
10. **Footprint**: origin at the body centre, through-hole parts too (unlike KLC F7.2). Pads match the symbol's pins, except `MP` and unplated holes. The courtyard is a simple outline: one block for the body and one for each row of pads, no notches between pads. The pin 1 triangle on F.SilkS stays visible after soldering: outside the body, clear of pads and other lines, pointing at the centre of pad 1 from its free side: from the outer end of the pad, or along the row if that is clear. QFN, QFP and BGA keep the KiCad style, a mark at the body corner.
11. **3D model is required**: `${X12LIB_DIR}/x12lib.3dshapes/<name>.step`. A model taken from the official library is copied here too and listed as a source, never linked by `${KICAD10_3DMODEL_DIR}`: that path depends on the KiCad version. The variable and the folder keep their names: boards store the full path.
12. **Copies** of official footprints keep their name and origin, whatever rules **Name** and **Footprint** say, unless a change is explicitly asked for. The passport names the original in `copied_from`. Same name in another library is no conflict: `x12lib:NAME` and `Package_SO:NAME` are different items.
13. **Documents by link only**: datasheets and drawings are not stored, the passport records them.

## Passport

Every part has `sources/<part>/part.toml`, made from [sources/_template/part.toml](sources/_template/part.toml).

14. **Every source used is listed**, one `[[source]]` each: datasheet, drawings, land pattern, pinout file, another library, 3D model, photo, a measured sample. Say what was taken from it, so that any dimension can be traced. At least one is needed.
15. **Every doubt is written down** as a `[[doubt]]`: what is not confirmed, the risk, how to check it. A chat or a commit body is not enough. Before using a part in a project, run `python3 tools/check.py --doubts <part>`. A settled doubt is deleted, its answer goes into the source.
16. **Working files** (generator specification, pin table, model script), if any, lie next to the passport. They are optional: a part drawn by hand has none.

| Status | Meaning | Set by |
|---|---|---|
| `generated` | Made, not fully compared with its sources | anyone |
| `checked` | Compared with its sources, `check.py` is clean | anyone |
| `proven` | A board with it was built and works | a person only |

## Manual edits

17. **The library file is the truth**, not `sources/`. A file that differs from its sum in the passport was edited by a person: never generate over it.
18. **Changing it afterwards**: a small edit of the file itself. If generating again is simpler, show the difference and ask first.
19. **After an edit** the part is compared again: `--seal` writes the new sums and sets the status back to `generated`.

## Do not break finished projects

20. The name, the numbers and positions of pins and pads, and the origin of a published part do not change. If they must: a new part with a new name, or the maintainer decides.
21. A symbol that others extend (`extends`) is not deleted or renamed.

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
