#!/usr/bin/env python3
"""Check x12lib against AGENTS.md. Stdlib only, Python 3.11+.

  check.py                            # whole library; exit 1 on errors
  check.py --klc <kicad-library-tools> --official <dir of official *.pretty>   # + KLC, + pins against official FPs
  check.py --official-models <3dmodels dir>   # + the official footprints that symbols use have a model file
  check.py --doubts [PART ...]        # what is not confirmed about the parts, from their passports
  check.py --seal <part>              # record the files' sums in the passport (new part, accepted manual edit)
"""
import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = "x12lib"
VAR = "X12LIB_DIR"
TYPES = """adc amplifier antenna battery bridge buzzer capacitor codec comparator connector converter crystal dac
diode display driver esd fiducial filter fpga fuse gate heatsink inductor interface isolator ldo led logic mcu
mechanical memory microphone module mosfet motor opamp optocoupler oscillator power-switch reference regulator
relay resistor rf sensor supervisor switch thermistor transceiver transformer transistor triac varistor""".split()
STATUSES = ("generated", "checked", "proven")
SOURCES = ("datasheet", "drawing", "pinout", "library", "model", "photo", "sample", "other")
FIELDS = {"Reference", "Value", "Footprint", "Datasheet", "Description"}
EXPECTED = {"F9.3": "model path outside the official library", "F7.2": "origin at the body centre, THT too",
            "S4.2": "supply and ground may stand on the sides",
            "S3.3": "outline width 0 (KiCad default) is accepted"}
RISKS = {"function": "the part may not work: pins, polarity, view",
         "fit": "the part may not fit or solder: holes, pads, body",
         "choice": "a value the datasheet lacks, chosen by us with a margin",
         "model": "the 3D model only"}
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.+-]*$")
TOKEN = re.compile(r'(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+)')


def sexpr(text):
    stack, cur = [], []
    for m in TOKEN.finditer(text):
        if m[1]:
            stack.append(cur)
            cur = []
        elif m[2]:
            done, cur = cur, stack.pop()
            cur.append(done)
        else:
            cur.append(m[3] if m[3] is not None else m[4])
    return cur[0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def walk(node, name):
    for c in node:
        if isinstance(c, list) and c:
            if c[0] == name:
                yield c
            yield from walk(c, name)


def sha(path):
    # line endings must not count as an edit: git stores every text file, STEP too, with LF
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def natural(s):
    return [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.split(r"(\d+)", s) if t]


class Library:
    def __init__(self, root, official=None, official_models=None):
        self.root, self.official, self.official_models = root, official, official_models
        self.errors, self.notes = [], []
        self.syms = {p.stem: p for p in sorted((root / f"{LIB}.kicad_symdir").glob("*.kicad_sym"))}
        self.fps = {p.stem: p for p in sorted((root / f"{LIB}.pretty").glob("*.kicad_mod"))}
        self.models = {p.name: p for p in sorted((root / f"{LIB}.3dshapes").iterdir()) if p.name != ".gitkeep"}
        self.parts, self.trees = {}, {}

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def load(self):
        for p in sorted((self.root / "sources").glob("*/part.toml")):
            if p.parent.name.startswith("_"):
                continue
            try:
                self.parts[p.parent.name] = tomllib.loads(p.read_text(encoding="utf-8"))
            except tomllib.TOMLDecodeError as e:
                self.err(p.relative_to(self.root), f"not valid TOML: {e}")
        for d in (self.syms, self.fps):
            for name, p in d.items():
                if not NAME.match(name) and name not in self.copies():
                    self.err(p.name, "name: only Latin letters, digits and - _ . +")
                try:
                    self.trees[p] = sexpr(p.read_text(encoding="utf-8"))
                except (IndexError, UnicodeDecodeError):
                    self.err(p.name, "not a readable KiCad file")

    def copies(self):
        """{footprint name: original LIB:NAME} of the footprints copied from the official library."""
        return {p["footprint"].partition(":")[2]: p["copied_from"] for p in self.parts.values()
                if p.get("copied_from") and p.get("footprint", "").startswith(f"{LIB}:")}

    def symbol(self, name):
        p = self.syms.get(name)
        found = kids(self.trees[p], "symbol") if p in self.trees else []
        return found[0] if found else None

    def files_of(self, part):
        """Library files the passport names: symbol, footprint and the models of that footprint."""
        out = []
        for key, d in (("symbol", self.syms), ("footprint", self.fps)):
            lib, _, name = part.get(key, "").partition(":")
            if lib == LIB and name in d:
                out.append(d[name])
        for p in [p for p in out if p.suffix == ".kicad_mod" and p in self.trees]:
            out += [self.models[Path(m[1]).name] for m in kids(self.trees[p], "model") if Path(m[1]).name in self.models]
        return out

    def check_passports(self):
        owned = set()
        for name, part in self.parts.items():
            w = f"sources/{name}"
            if part.get("type") not in TYPES:
                self.err(w, f"type {part.get('type')!r} is not in TYPES")
            if part.get("status") not in STATUSES:
                self.err(w, f"status must be one of {', '.join(STATUSES)}")
            if not part.get("source"):
                self.err(w, "no [[source]]: list what the part was made from")
            for i, s in enumerate(part.get("source", []), 1):
                if s.get("kind") not in SOURCES:
                    self.err(w, f"source {i}: kind must be one of {', '.join(SOURCES)}")
                if not s.get("url") and not s.get("note"):
                    self.err(w, f"source {i}: needs url or note")
                if not s.get("used_for"):
                    self.err(w, f"source {i}: used_for is empty")
            for i, d in enumerate(part.get("doubt", []), 1):
                if d.get("risk") not in RISKS:
                    self.err(w, f"doubt {i}: risk must be one of {', '.join(RISKS)}")
                if not d.get("what") or not d.get("check"):
                    self.err(w, f"doubt {i}: needs what (not confirmed) and check (how to settle it)")
            if not part.get("symbol") and not part.get("footprint"):
                self.err(w, "neither symbol nor footprint")
            for key, d in (("symbol", self.syms), ("footprint", self.fps)):
                lib, _, item = part.get(key, "").partition(":")
                if lib == LIB and item not in d:
                    self.err(w, f"{key} {part[key]} does not exist")
            if part.get("copied_from"):
                lib, _, item = part["copied_from"].partition(":")
                if not part.get("footprint", "").startswith(f"{LIB}:") or not item or lib == LIB:
                    self.err(w, f"copied_from must be an official LIB:NAME, and footprint its copy in {LIB}")
                elif part["footprint"] != f"{LIB}:{item}":
                    self.notes.append(f"{w}: the copy of {part['copied_from']} was renamed: only if explicitly asked for")
            files = self.files_of(part)
            owned.update(files)
            sums = part.get("files", {})
            actual = {str(p.relative_to(self.root)): sha(p) for p in files}
            for f in sorted(set(actual) - set(sums)):
                self.err(w, f"{f} has no sum: run check.py --seal {name}")
            for f in sorted(set(sums) - set(actual)):
                self.err(w, f"{f} is in [files] but not used by the part: run check.py --seal {name}")
            for f in sorted(f for f in actual if f in sums and sums[f] != actual[f]):
                self.notes.append(f"{w}: {f} was edited after the last --seal (status {part.get('status')} no longer holds)")
            for f in files:
                if f in self.trees:
                    self.check_type(f, part.get("type"))
        for p in [*self.syms.values(), *self.fps.values(), *self.models.values()]:
            if p not in owned:
                self.err(p.relative_to(self.root), "no passport in sources/ names it")

    def check_type(self, path, typ):
        if path.suffix == ".kicad_mod":
            tags = kids(self.trees[path], "tags")
            words = tags[0][1].split() if tags else []
        else:
            sym = self.symbol(path.stem)
            words = next((p[2].split() for p in kids(sym or [], "property") if p[1] == "ki_keywords"), [])
        if [w.lower() for w in words[:1]] != [typ]:  # official footprints write "LED"
            self.err(path.name, f"first keyword must be the type {typ!r}, found {words[:1] or 'none'}")

    def check_symbols(self):
        for name, path in self.syms.items():
            if path not in self.trees:
                continue
            found = [s[1] for s in kids(self.trees[path], "symbol")]
            if found != [name]:
                self.err(path.name, f"must hold exactly the symbol {name}, holds {', '.join(found) or 'none'}")
                continue
            sym = self.symbol(name)
            props = {p[1]: p[2] for p in kids(sym, "property")}
            extra = [k for k in props if k not in FIELDS and not k.startswith(("ki_", "Sim."))]
            if extra:
                self.err(path.name, f"fields the official library does not have: {', '.join(extra)}")
            base, seen = sym, {name}
            while ext := kids(base, "extends"):
                parent = ext[0][1]
                if parent in seen or self.symbol(parent) is None:
                    self.err(path.name, f"extends {parent}: no such symbol, or a loop")
                    base = None
                    break
                seen.add(parent)
                base = self.symbol(parent)
            if base is not None and props.get("Footprint"):
                self.check_pins(path.name, base, props["Footprint"])

    def check_pins(self, where, sym, ref):
        lib, _, name = ref.partition(":")
        if lib == LIB:
            path = self.fps.get(name)
        elif self.official:
            path = self.official / f"{lib}.pretty" / f"{name}.kicad_mod"
        else:
            self.notes.append(f"{where}: {ref} not compared (no --official)")
            return
        if not path or not path.exists():
            self.err(where, f"Footprint {ref} does not exist")
            return
        tree = self.trees.get(path) or sexpr(path.read_text(encoding="utf-8"))
        if lib != LIB:
            self.check_official_model(where, ref, tree)
        pads = {p[1] for p in kids(tree, "pad") if p[1] and p[2] != "np_thru_hole"}
        pins = set()
        for n in walk(sym, "number"):
            pins.update(n[1][1:-1].split(",") if n[1].startswith("[") else [n[1]])
        for label, diff in (("pins without a pad", pins - pads),
                            ("pads without a pin", {p for p in pads - pins if not p.startswith("MP")})):
            if diff:
                self.err(where, f"{label} in {ref}: {', '.join(sorted(diff, key=natural))}")

    def check_official_model(self, where, ref, tree):
        if not self.official_models:
            self.notes.append(f"{where}: 3D model of {ref} not checked (no --official-models)")
            return
        files = [re.sub(r"^\$\{KICAD\d*_3DMODEL_DIR\}/", "", m[1]) for m in kids(tree, "model")]
        if not files or not all((self.official_models / f).is_file() for f in files):
            self.err(where, f"{ref} has no 3D model file: copy the footprint into {LIB} and add a model")

    def check_footprints(self):
        for name, path in self.fps.items():
            tree = self.trees.get(path)
            if not tree:
                continue
            if tree[1] != name:
                self.err(path.name, f"file name and footprint name {tree[1]} differ")
            pts = []
            for g in tree:
                if isinstance(g, list) and g and str(g[0]).startswith("fp_") and ["layer", "F.Fab"] in g:
                    xy = {k: [float(v) for v in kids(g, k)[0][1:3]] for k in ("start", "mid", "end", "center") if kids(g, k)}
                    if g[0] == "fp_circle":
                        (cx, cy), (ex, ey) = xy["center"], xy["end"]
                        r = ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5
                        pts += [[cx - r, cy - r], [cx + r, cy + r]]
                    else:
                        pts += xy.values()
                        pts += [[float(p[1]), float(p[2])] for p in walk(g, "xy")]
            if not pts:
                self.err(path.name, "no body on F.Fab")
            else:
                cx, cy = ((min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1))
                if max(abs(cx), abs(cy)) > 0.05 and name not in self.copies():
                    self.err(path.name, f"origin is not the body centre: F.Fab centre at ({cx:+.2f}, {cy:+.2f})")
            models = [m[1] for m in kids(tree, "model")]
            if not models:
                self.err(path.name, "no 3D model")
            for m in models:
                prefix = f"${{{VAR}}}/{LIB}.3dshapes/"
                if not m.startswith(prefix):
                    self.err(path.name, f"model path must start with {prefix}: {m}")
                elif m[len(prefix):] not in self.models:
                    self.err(path.name, f"model file missing: {m}")

    def check_klc(self, klt):
        """Official KLC checkers; findings in EXPECTED or in the passport's [[expected]] do not count."""
        allowed = {}
        for part in self.parts.values():
            for f in self.files_of(part):
                allowed.setdefault(f, set()).update(e["rule"] for e in part.get("expected", []))
        with tempfile.TemporaryDirectory() as tmp:
            opts = []
            if self.official:  # S5.1 looks up <lib>.pretty in one directory: ours next to the official ones
                for d in [*self.official.resolve().glob("*.pretty"), self.root / f"{LIB}.pretty"]:
                    (Path(tmp) / d.name).symlink_to(d, target_is_directory=True)
                opts = ["--footprints", tmp]
            else:
                self.notes.append("KLC S5.1 (footprint of a symbol) not checked (no --official)")
            self.run_klc(klt, "check_symbol.py", self.syms, opts, allowed, set() if opts else {"S5.1"})
            self.run_klc(klt, "check_footprint.py", self.fps, [], allowed, set())

    def run_klc(self, klt, script, files, opts, allowed, skip):
        for path in files.values():
            r = subprocess.run([sys.executable, "-E", "-s", str(klt / "library_utils/klc-check" / script), "-vv",
                                "--nocolor", *opts, str(path)], capture_output=True, text=True)
            rules = set(re.findall(r"Violating ([A-Z]+\d*\.?\d*)", r.stdout))
            if r.returncode and not rules:
                self.err(path.name, "KLC checker failed: " + (r.stderr or r.stdout).strip()[-300:])
            bad = rules - set(EXPECTED) - skip - allowed.get(path, set())
            if bad:
                self.err(path.name, f"KLC {', '.join(sorted(bad))}\n" + r.stdout.rstrip())

    def doubts(self, names):
        """Lines of the report: the [[doubt]] entries by risk, then the parts nobody compared with a source."""
        parts = {} if names else self.parts
        for n in names:  # a part, or a symbol or footprint as a project names it
            item = n if ":" in n else f"{LIB}:{n}"
            found = {k: p for k, p in self.parts.items() if k == n or item in (p.get("symbol"), p.get("footprint"))}
            if not found:
                sys.exit(f"{n}: no part, symbol or footprint of that name")
            parts.update(found)
        out, total = [], 0
        for risk, meaning in RISKS.items():
            found = [(n, d) for n, p in parts.items() for d in p.get("doubt", []) if d.get("risk") == risk]
            total += len(found)
            if found:
                out.append(f"{risk.upper()} ({len(found)}): {meaning}")
                for n, d in found:
                    out += [f"  {n}: {d.get('what')}", f"      check: {d.get('check')}"]
                out.append("")
        bare = [n for n, p in parts.items() if p.get("status") == "generated" and not p.get("doubt")]
        copies = [n for n in bare if parts[n].get("copied_from")]
        other = [n for n in bare if n not in copies]
        if copies:
            out.append(f"NOT COMPARED ({len(copies)}): copies of official footprints, the model was compared with the "
                       "footprint only" + (": " + ", ".join(copies) if names else ""))
        if other:
            out.append(f"NOT COMPARED ({len(other)}), status generated without a [[doubt]]: {', '.join(other)}")
        out.append(f"{total} doubts in {sum(bool(p.get('doubt')) for p in parts.values())} of {len(parts)} parts")
        return out

    def seal(self, name):
        path = self.root / "sources" / name / "part.toml"
        if name not in self.parts:
            sys.exit(f"no valid passport {path}")
        text = path.read_text(encoding="utf-8")
        old = self.parts[name].get("files", {})
        new = {str(p.relative_to(self.root)): sha(p) for p in self.files_of(self.parts[name])}
        if old == new:
            print(f"{name}: sums are up to date")
            return
        head = re.split(r"(?m)^\[files\][^\n]*\n?", text)[0].rstrip()
        if old:  # an accepted edit has to be compared with the datasheet again
            head = re.sub(r'(?m)^status\s*=\s*"[^"]*"', 'status = "generated"', head, count=1)
        path.write_text(head + "\n[files]\n" + "".join(f'"{f}" = "{s}"\n' for f, s in new.items()), encoding="utf-8")
        print(f"{name}: {len(new)} files sealed" + (", status generated" if old else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--klc", type=Path, help="kicad-library-tools clone: run the KLC checkers too")
    ap.add_argument("--official", type=Path, help="directory with the official *.pretty libraries")
    ap.add_argument("--official-models", type=Path, help="directory with the official 3D models (*.3dshapes)")
    ap.add_argument("--seal", metavar="PART", help="write the sums of the part's files into its passport")
    ap.add_argument("--doubts", metavar="PART", nargs="*", help="list what is not confirmed, by risk; PART: passport, symbol or footprint name; none: all")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    a = ap.parse_args()
    lib = Library(a.root.resolve(), a.official, a.official_models)
    lib.load()
    if a.doubts is not None:
        print("\n".join([f"ERROR: {e}" for e in lib.errors] + lib.doubts(a.doubts)))
        sys.exit(bool(lib.errors))
    if a.seal:
        lib.seal(a.seal)
        return
    lib.check_passports()
    lib.check_symbols()
    lib.check_footprints()
    if a.klc:
        lib.check_klc(a.klc.resolve())
    for n in lib.notes:
        print(f"note: {n}")
    for e in lib.errors:
        print(f"ERROR: {e}")
    print(f"{len(lib.parts)} parts, {len(lib.syms)} symbols, {len(lib.fps)} footprints: {len(lib.errors)} errors")
    sys.exit(bool(lib.errors))


if __name__ == "__main__":
    main()
