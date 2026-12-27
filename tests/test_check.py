"""check.py on a small library made in a temp dir: clean, then one fault at a time."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check  # noqa: E402

SYM = '''(kicad_symbol_lib (version 20251024)
 (symbol "P1" (property "Reference" "J") (property "Value" "P1") (property "Footprint" "x12lib:F1")
  (property "ki_keywords" "connector test")
  (symbol "P1_1_1" (pin passive line (name "A") (number "1")) (pin passive line (name "B") (number "2")))))'''
FP = '''(footprint "F1" (tags "connector test")
 (fp_rect (start -2 -1) (end 2 1) (layer "F.Fab"))
 (pad "1" smd rect (at -1 0)) (pad "2" smd rect (at 1 0)) (pad "MP" smd rect (at 0 1)) (pad "" np_thru_hole circle (at 0 0))
 (model "${X12LIB_DIR}/x12lib.3dshapes/F1.step"))'''
PART = '''type = "connector"
status = "checked"
symbol = "x12lib:P1"
footprint = "x12lib:F1"
[[source]]
kind = "datasheet"
url = "https://example.com/ds.pdf"
used_for = "all"
[[source]]
kind = "sample"
note = "caliper"
used_for = "lead"
[files]
'''


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sym = self.root / "x12lib.kicad_symdir/P1.kicad_sym"
        self.fp = self.root / "x12lib.pretty/F1.kicad_mod"
        self.part = self.root / "sources/P1/part.toml"
        for p, t in ((self.sym, SYM), (self.fp, FP), (self.root / "x12lib.3dshapes/F1.step", "STEP"), (self.part, PART)):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(t)
        self.lib().seal("P1")

    def lib(self):
        lib = check.Library(self.root)
        lib.load()
        return lib

    def run_check(self):
        lib = self.lib()
        lib.check_passports()
        lib.check_symbols()
        lib.check_footprints()
        return lib

    def swap(self, path, old, new):
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))

    def assertError(self, part):
        self.assertTrue(any(part in e for e in self.run_check().errors), self.run_check().errors)

    def test_clean(self):
        lib = self.run_check()
        self.assertEqual((lib.errors, lib.notes), ([], []))

    def test_first_seal_keeps_status(self):
        self.assertEqual(self.lib().parts["P1"]["status"], "checked")
        self.assertEqual(len(self.lib().parts["P1"]["files"]), 3)

    def test_manual_edit_is_a_note_and_seal_resets_status(self):
        self.swap(self.sym, '"A"', '"AA"')
        lib = self.run_check()
        self.assertEqual(lib.errors, [])
        self.assertIn("edited after the last --seal", lib.notes[0])
        self.lib().seal("P1")
        self.assertEqual(self.lib().parts["P1"]["status"], "generated")
        self.assertEqual(self.run_check().notes, [])

    def test_vendor_field(self):
        self.swap(self.sym, '(property "Value" "P1")', '(property "Value" "P1") (property "lcsc" "C1")')
        self.assertError("does not have: lcsc")

    def test_pins_against_pads(self):
        self.swap(self.sym, '(number "2")', '(number "3")')
        self.assertError("pins without a pad in x12lib:F1: 3")
        self.assertError("pads without a pin in x12lib:F1: 2")

    def test_origin(self):
        self.swap(self.fp, "(start -2 -1) (end 2 1)", "(start 0 -1) (end 4 1)")
        self.assertError("F.Fab centre at (+2.00, +0.00)")

    def test_copy_keeps_origin(self):
        self.swap(self.fp, "(start -2 -1) (end 2 1)", "(start 0 -1) (end 4 1)")
        self.swap(self.part, 'footprint = "x12lib:F1"', 'footprint = "x12lib:F1"\ncopied_from = "Conn:F1"')
        self.assertEqual(self.run_check().errors, [])

    def test_official_footprint_needs_a_model_file(self):
        official, models = self.root / "off", self.root / "models"
        (official / "Conn.pretty").mkdir(parents=True)
        (official / "Conn.pretty/F9.kicad_mod").write_text(
            FP.replace("${X12LIB_DIR}/x12lib.3dshapes/F1.step", "${KICAD10_3DMODEL_DIR}/Conn.3dshapes/F9.step"))
        self.swap(self.sym, "x12lib:F1", "Conn:F9")
        lib = check.Library(self.root, official, models)
        lib.load()
        lib.check_symbols()
        self.assertIn("Conn:F9 has no 3D model file", lib.errors[0])
        (models / "Conn.3dshapes").mkdir(parents=True)
        (models / "Conn.3dshapes/F9.step").write_text("STEP")
        lib.errors.clear()
        lib.check_symbols()
        self.assertEqual(lib.errors, [])

    def test_missing_model(self):
        (self.root / "x12lib.3dshapes/F1.step").unlink()
        self.assertError("model file missing")

    def test_type_first(self):
        self.swap(self.fp, "connector test", "test connector")
        self.assertError("first keyword must be the type")

    def test_type_in_any_case(self):
        self.swap(self.fp, "connector test", "CONNECTOR test")
        self.assertEqual(self.run_check().errors, [])

    def test_no_passport(self):
        self.part.unlink()
        self.assertError("no passport")

    def test_source_without_url_or_note(self):
        self.swap(self.part, 'note = "caliper"\n', "")
        self.assertError("source 2: needs url or note")

    def test_no_sources(self):
        text = self.part.read_text()
        self.part.write_text(text[:text.index("[[source]]")] + text[text.index("[files]"):])
        self.assertError("no [[source]]")

    def test_extends_missing_parent(self):
        self.swap(self.sym, '(symbol "P1" ', '(symbol "P1" (extends "GONE") ')
        self.assertError("extends GONE")

    def test_line_endings_are_no_edit(self):
        step = self.root / "x12lib.3dshapes/F1.step"
        step.write_bytes(b"A\nB\n")
        unix = check.sha(step)
        step.write_bytes(b"A\r\nB\r\n")
        self.assertEqual(check.sha(step), unix)

    DOUBT = '[[doubt]]\nrisk = "fit"\nwhat = "hole"\ncheck = "measure"\n[files]'

    def test_doubts_listed_by_part_symbol_and_footprint(self):
        self.swap(self.part, "[files]", self.DOUBT)
        self.assertEqual(self.run_check().errors, [])
        for names in ([], ["P1"], ["x12lib:P1"], ["F1"]):
            out = "\n".join(self.lib().doubts(names))
            self.assertIn("P1: hole", out)
            self.assertIn("1 doubts in 1 of 1 parts", out)

    def test_doubt_incomplete(self):
        self.swap(self.part, "[files]", self.DOUBT.replace('"fit"', '"maybe"').replace('check = "measure"\n', ""))
        self.assertEqual(len(self.run_check().errors), 2)

    def test_generated_without_doubt_is_reported(self):
        self.swap(self.part, '"checked"', '"generated"')
        self.assertIn("without a [[doubt]]: P1", "\n".join(self.lib().doubts([])))


if __name__ == "__main__":
    unittest.main()
