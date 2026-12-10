import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))


def _run(*args, cwd):
    env = {**os.environ, "PYTHONPATH": str(REPO / "src")}
    return subprocess.run(
        [sys.executable, "-m", "standards.cli", *args],
        cwd=str(cwd), capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL,
    )


class TemplateCommandTests(unittest.TestCase):
    def test_no_name_lists_every_template(self):
        with tempfile.TemporaryDirectory() as d:
            res = _run("template", cwd=d)
        self.assertEqual(res.returncode, 0, res.stderr)
        names = res.stdout.split()
        for name in ("adr", "rfc", "incident", "guide", "discovery-note", "prd",
                     "source-map", "STANDARDS"):
            self.assertIn(name, names)
        self.assertNotIn("README", names)

    def test_prints_the_bundled_template(self):
        expected = (REPO / "docs/templates/incident-template.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            res = _run("template", "incident", cwd=d)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, expected)

    def test_the_repos_own_copy_wins(self):
        with tempfile.TemporaryDirectory() as d:
            local = Path(d) / "docs/templates/incident-template.md"
            local.parent.mkdir(parents=True)
            local.write_text("# Our incident template\n", encoding="utf-8")
            res = _run("template", "incident", d, cwd=REPO)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, "# Our incident template\n")

    def test_unknown_name_fails_with_the_list(self):
        with tempfile.TemporaryDirectory() as d:
            res = _run("template", "nope", cwd=d)
        self.assertEqual(res.returncode, 2)
        self.assertIn("unknown template 'nope'", res.stderr)
        self.assertIn("incident", res.stderr)


if __name__ == "__main__":
    unittest.main()
