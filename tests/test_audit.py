import json
import os
import unittest
from collections import Counter
from pathlib import Path

from rattle_assure.bazel import classify_axiom
from rattle_assure.checks import RULES, audit
from rattle_assure.cli import main
from rattle_assure.lexer import mask
from rattle_assure.report import to_json, to_markdown, to_sarif

FIX = Path(__file__).parent / "fixtures"


def rules_in(path: Path) -> Counter:
    return Counter(f.rule for f in audit(path).findings)


class FootgunFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit(FIX / "footguns")
        cls.rules = Counter(f.rule for f in cls.report.findings)

    def test_every_rule_fires_except_ra100_and_ra108(self):
        expected = {r for r in RULES if not r.startswith("RA3")} - {"RA100", "RA108"}
        missing = expected - set(self.rules)
        self.assertFalse(missing, f"rules that never fired on the footgun fixture: {sorted(missing)}")

    def test_axioms_classified(self):
        msgs = {f.rule: [] for f in self.report.findings}
        for f in self.report.findings:
            msgs[f.rule].append(f.message)
        self.assertEqual(self.rules["RA105"], 2)  # lem, ac
        self.assertEqual(self.rules["RA106"], 1)  # Postulates.digit via AXIOMS variable
        self.assertEqual(self.rules["RA107"], 2)  # app::ffi::*, zlib

    def test_imports(self):
        self.assertEqual(self.rules["RA110"], 1)
        self.assertEqual(self.rules["RA111"], 1)
        self.assertEqual(self.rules["RA112"], 1)
        self.assertEqual(self.report.imports, 4)

    def test_verdict(self):
        self.assertEqual(self.report.verdict(), "partially-proved")


class CleanFixture(unittest.TestCase):
    def test_no_contract_footguns(self):
        found = {r for r in rules_in(FIX / "clean") if r.startswith("RA2")}
        self.assertEqual(found, set(), "lookalike correct code must not be flagged")

    def test_verdict_proved(self):
        self.assertEqual(audit(FIX / "clean").verdict(), "proved")


class NoBuild(unittest.TestCase):
    def test_no_proof_evidence(self):
        r = audit(FIX / "nobuild")
        self.assertEqual(r.verdict(), "no-proof-evidence")
        self.assertEqual(r.findings[0].rule, "RA100")


class Upstream(unittest.TestCase):
    """Fixtures copied from anthropics/rattle (Apache-2.0)."""

    def test_classical_axioms_example(self):
        c = rules_in(FIX / "upstream/tests/prover/axioms/classical")
        self.assertGreaterEqual(c["RA105"], 1)

    def test_assuming_example(self):
        r = audit(FIX / "upstream/tests/programs/assuming")
        axioms = sorted(f.message for f in r.findings if f.rule == "RA107")
        self.assertTrue(any("assuming::swap_bytes" in m for m in axioms))
        self.assertTrue(any("assuming::text::*" in m for m in axioms))
        self.assertGreaterEqual(r.imports, 2)

    def test_cat_is_clean(self):
        r = audit(FIX / "upstream/tests/programs/cat")
        bad = [f for f in r.findings if f.severity in ("high", "medium")]
        self.assertEqual(bad, [])

    def test_unproved_tool(self):
        self.assertGreaterEqual(rules_in(FIX / "upstream/tools/frames/cli")["RA101"], 1)

    def test_libc_imports(self):
        r = audit(FIX / "upstream/tests/ffi/libc")
        self.assertGreaterEqual(r.imports, 9)


class Units(unittest.TestCase):
    def test_mask_keeps_offsets(self):
        src = 'let s = "a -- b"; // c\n/* x /* y */ */ \'q\' \'a'
        m = mask(src)
        self.assertEqual(len(m), len(src))
        self.assertNotIn("--", m)
        self.assertIn("'a", m)  # a lifetime survives

    def test_classify(self):
        self.assertEqual(classify_axiom("Prim.Axiom.lem"), "classical")
        self.assertEqual(classify_axiom("Postulates.digit"), "logic")
        self.assertEqual(classify_axiom("app::strlen"), "foreign")
        self.assertEqual(classify_axiom("zlib"), "foreign")


class Output(unittest.TestCase):
    def test_formats(self):
        r = audit(FIX / "footguns")
        data = json.loads(to_json(r))
        self.assertEqual(data["summary"]["verdict"], "partially-proved")
        self.assertTrue(all("why" in f and "docs" in f for f in data["findings"]))
        sarif = json.loads(to_sarif(r))
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertTrue(sarif["runs"][0]["results"])
        self.assertIn("# Rattle trust report", to_markdown(r))

    def test_fail_on(self):
        self.assertEqual(main([str(FIX / "footguns"), "--fail-on", "high", "-o", os.devnull]), 1)
        self.assertEqual(main([str(FIX / "clean"), "--fail-on", "medium", "-o", os.devnull]), 0)


class DiffMode(unittest.TestCase):
    """An agent 'gets a pass' by weakening things. Diff mode must catch each move."""

    def test_catches_agent_shortcuts(self):
        import shutil
        import subprocess
        import tempfile

        from rattle_assure.diff import diff

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git = lambda *a: subprocess.run(["git", "-C", tmp, *a], check=True, capture_output=True)
            git("init", "-q")
            git("config", "user.email", "t@example.invalid")
            git("config", "user.name", "t")
            (repo / "src").mkdir()
            (repo / "BUILD.bazel").write_text('rattle_library(name = "c", root = "src/lib.rt")\n')
            (repo / "src/lib.rt").write_text(encoding="utf-8", data=
                "#[total]\n"
                "pub fn get(v: &Vec<u8>, i: usize) -> u8\n"
                "    requires { i < length v.now }\n"
                "    ensures { result ≡ at v.now i }\n"
                "    ensures { result < 200 }\n"
                "{\n    v[i]\n}\n"
            )
            git("add", "-A")
            git("commit", "-qm", "base")
            # the shortcuts
            (repo / "BUILD.bazel").write_text(
                'rattle_library(name = "c", root = "src/lib.rt", unproved = ["hard"], axioms = ["Prim.Axiom.lem"])\n'
            )
            (repo / "src/lib.rt").write_text(encoding="utf-8", data=
                "#[partial]\n"
                "pub fn get(v: &Vec<u8>, i: usize) -> u8\n"
                "    requires { i < length v.now }\n"
                "    requires { i ≡ 0 }\n"
                "    ensures { result ≡ at v.now i }\n"
                "{\n    v[i]\n}\n"
            )
            report = diff(repo, "HEAD")
            self.assertEqual(report.verdict(), "weakened")
            rules = Counter(f.rule for f in report.findings)
            self.assertGreaterEqual(rules["RA300"], 2, rules)  # unproved module + classical axiom
            self.assertEqual(rules["RA301"], 1, rules)  # lost `result < 200`
            self.assertEqual(rules["RA303"], 1, rules)  # new requires
            self.assertEqual(rules["RA304"], 1, rules)  # total -> partial

            # no change, no findings
            git("add", "-A")
            git("commit", "-qm", "head")
            clean = diff(repo, "HEAD")
            self.assertEqual(clean.findings, [])
            self.assertEqual(clean.verdict(), "no-new-assumptions")


if __name__ == "__main__":
    unittest.main()
