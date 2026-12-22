"""Check the real command against an independent four-row truth table."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, data=b""):
    return subprocess.run(
        [sys.executable, "-IBS", "demo.py", *args], cwd=ROOT,
        input=data, capture_output=True, timeout=10, check=False,
    )


class Demo(unittest.TestCase):
    def test_readme_transcript(self):
        result = run()
        self.assertEqual((result.returncode, result.stderr), (1, b""))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"\x60{3}text\n(.*?)\x60{3}", readme, re.S),
                         [result.stdout.decode().replace("\r\n", "\n")])

    def test_sample_and_counterexample(self):
        sample = run("--sample")
        self.assertEqual((sample.returncode, sample.stderr), (0, b""))
        result = run("--audit", data=sample.stdout)
        self.assertEqual((result.returncode, result.stderr), (1, b""))
        self.assertEqual(result.stdout.decode().splitlines(), [
            "Current votes: Wait -> Ready",
            "Reject: 2 of 4 cases differ.",
            "Example where the rules disagree:",
            "  Editor: yes", "  Legal: pending",
            "  Original: Wait | Rewrite: Ready",
        ])

    def test_all_votes_under_both_rules(self):
        for editor, legal, before, changed in [
            (False, False, "Wait", "Wait"),
            (False, True, "Wait", "Ready"),
            (True, False, "Wait", "Ready"),
            (True, True, "Ready", "Ready"),
        ]:
            for rule, after, code in [("both", before, 0), ("either", changed, 1)]:
                with self.subTest(editor=editor, legal=legal, rule=rule):
                    data = json.dumps(dict(requirement=rule, editor=editor, legal=legal))
                    result = run("--audit", data=data.encode())
                    self.assertEqual((result.returncode, result.stderr), (code, b""))
                    lines = result.stdout.decode().splitlines()
                    self.assertEqual(lines[0], f"Current votes: {before} -> {after}")
                    expected = "Reject: 2 of 4 cases differ." if code else "Match: all 4 cases agree."
                    self.assertEqual(lines[1], expected)

    def test_malformed_or_ambiguous_proposal_cannot_pass(self):
        good = b'{"requirement":"both","editor":true,"legal":false}'
        for raw in (
            b"", b"[]", b"\xff", b'{"requirement":"both"}', good + good,
            good.replace(b"true", b"1"), good.replace(b"false", b'"no"'),
            good.replace(b"both", b"all"), good.replace(b"both", b"both "),
            b'{"original":"either",' + good[1:],
            b'{"requirement":"either",' + good[1:],
            br'{"\u006cegal":true,' + good[1:],
            good.ljust(1025), b"[" * 512 + b"]" * 512,
        ):
            with self.subTest(raw=raw[:65]):
                result = run("--audit", data=raw)
                self.assertEqual((result.returncode, result.stdout), (2, b""))
                self.assertTrue(result.stderr.startswith(b"INVALID:"))
        self.assertEqual(run("--audit", data=good.ljust(1024)).returncode, 0)
