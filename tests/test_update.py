import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def _adopt(target):
    """init the kit then roll the marker's kit_version back to simulate an older adoption."""
    from standards.init import run_init
    from standards.marker import MARKER_NAME
    run_init(target, profile="library", adopted="2026-05-29")
    marker_path = target / MARKER_NAME
    data = json.loads(marker_path.read_text(encoding="utf-8"))
    data["kit_version"] = "0.5.0"
    marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class UpdateTests(unittest.TestCase):
    def test_unchanged_kit_tracked_is_not_a_conflict(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            report = run_update(target)
            self.assertNotIn("docs/STANDARDS.md", report["conflicts"])

    def test_update_keeps_adopter_owned_marker_keys(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["check"] = {"changelog": "error"}
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            run_update(target)
            after = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertEqual(after.get("check"), {"changelog": "error"})

    def test_update_rewrites_an_infra_profile_as_application(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["profile"] = "infra"  # an adoption from before ADR-0025
            data.pop("profiles")
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            run_update(target)
            after = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertEqual(after["profile"], "application")
            self.assertEqual(after["profiles"], ["application"])

    def test_update_keeps_combined_profiles_and_fills_them_in_for_old_markers(self):
        from standards.init import run_init
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            run_init(target, profile="library,data", adopted="2026-05-29")
            run_update(target)
            marker_path = target / MARKER_NAME
            after = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertEqual(after["profiles"], ["library", "data"])
            self.assertEqual(after["profile"], "library")
            after.pop("profiles")  # a marker from before ADR-0025
            marker_path.write_text(json.dumps(after, indent=2) + "\n", encoding="utf-8")
            run_update(target)
            again = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertEqual(again["profiles"], ["library"])

    def test_update_leaves_existing_adopters_on_advise(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data.pop("hook_mode", None)  # an adoption from before ADR-0023
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            run_update(target)
            after = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertNotIn("hook_mode", after)

    def test_edited_kit_tracked_produces_sidecar_not_overwrite(self):
        from standards.__about__ import __version__
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            edited = target / "docs" / "STANDARDS.md"
            edited.write_text("MY LOCAL EDITS\n", encoding="utf-8")
            report = run_update(target)
            self.assertIn("docs/STANDARDS.md", report["conflicts"])
            self.assertEqual(edited.read_text(encoding="utf-8"), "MY LOCAL EDITS\n")
            self.assertTrue((target / f"docs/STANDARDS.md.kit-{__version__}").is_file())

    def test_partial_unedited_block_is_spliced(self):
        from standards.managed import find_block
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            agents = target / "AGENTS.md"
            text = agents.read_text(encoding="utf-8")
            agents.write_text(text + "\n## My team notes\nlocal\n", encoding="utf-8")
            report = run_update(target)
            self.assertIn("AGENTS.md", report["spliced"])
            after = agents.read_text(encoding="utf-8")
            self.assertIn("## My team notes", after)
            self.assertIsNotNone(find_block(after))

    def test_partial_edited_block_produces_sidecar(self):
        from standards.__about__ import __version__
        from standards.managed import splice_block
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            agents = target / "AGENTS.md"
            agents.write_text(splice_block(agents.read_text(encoding="utf-8"),
                                           "I HACKED THE CONTRACT"), encoding="utf-8")
            report = run_update(target)
            self.assertIn("AGENTS.md", report["conflicts"])
            self.assertTrue((target / f"AGENTS.md.kit-{__version__}").is_file())

    def test_update_reports_removed_discovery_workflow_payload(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["tracked"]["docs/discovery/captured/README.md"] = "old"
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            report = run_update(target)
            self.assertIn("docs/discovery/captured/README.md", report["removed"])

    def test_update_prunes_removed_entries_so_it_converges(self):
        from standards.marker import MARKER_NAME, read_marker
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["tracked"]["docs/gone.md"] = "old"  # no longer in the payload
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            first = run_update(target)
            self.assertIn("docs/gone.md", first["removed"])
            self.assertNotIn("docs/gone.md", read_marker(target).get("tracked", {}))
            second = run_update(target)  # the marker has converged; no ghost re-report
            self.assertNotIn("docs/gone.md", second["removed"])

    def test_update_rejects_a_profile_less_marker_without_touching_files(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        for dry_run in (False, True):  # both modes reject before any writes
            with tempfile.TemporaryDirectory() as d:
                target = Path(d)
                _adopt(target)
                (target / "docs" / "STANDARDS.md").unlink()  # update would re-add this
                marker_path = target / MARKER_NAME
                data = json.loads(marker_path.read_text(encoding="utf-8"))
                data.pop("profile", None)
                data.pop("profiles", None)  # a dict marker that parses but has no profile
                marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):  # clean error, not a KeyError traceback
                    run_update(target, dry_run=dry_run)
                self.assertFalse(
                    (target / "docs" / "STANDARDS.md").exists(),
                    f"dry_run={dry_run}: files changed before the marker was rejected",
                )

    def test_update_dry_run_does_not_prune_removed_entries(self):
        from standards.marker import MARKER_NAME, read_marker
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["tracked"]["docs/gone.md"] = "old"
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            report = run_update(target, dry_run=True)
            self.assertIn("docs/gone.md", report["removed"])
            self.assertIn("docs/gone.md", read_marker(target).get("tracked", {}))

    def test_update_follows_the_recorded_agents(self):
        from standards.init import run_init
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            run_init(target, profile="library", adopted="2026-05-29", agents=["copilot"])
            (target / ".github" / "hooks" / "standards.json").unlink()
            report = run_update(target)
            self.assertIn(".github/hooks/standards.json", report["added"])
            self.assertFalse((target / ".claude" / "settings.json").exists())

    def test_update_without_agents_keeps_the_claude_hook_file(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data.pop("agents", None)  # an adoption from before the agents choice
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            run_update(target)
            after = json.loads(marker_path.read_text(encoding="utf-8"))
            self.assertTrue((target / ".claude" / "settings.json").is_file())
            self.assertFalse((target / ".github" / "hooks").exists())
            self.assertNotIn("agents", after)

    def test_update_with_broken_agents_keeps_the_claude_hook_file(self):
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        for broken in (["cluade"], [None], ["copilot", "cursor"], "copilot"):
            with self.subTest(agents=broken), tempfile.TemporaryDirectory() as d:
                target = Path(d)
                _adopt(target)
                marker_path = target / MARKER_NAME
                data = json.loads(marker_path.read_text(encoding="utf-8"))
                data["agents"] = broken
                marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                run_update(target)
                self.assertTrue((target / ".claude" / "settings.json").is_file())
                self.assertFalse((target / ".github" / "hooks").exists())

    def test_scaffold_once_never_touched(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            cs = target / "ai" / "current-state.md"
            cs.write_text("MY STATE\n", encoding="utf-8")
            run_update(target)
            self.assertEqual(cs.read_text(encoding="utf-8"), "MY STATE\n")

    def test_dry_run_writes_nothing(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            edited = target / "docs" / "STANDARDS.md"
            edited.write_text("LOCAL\n", encoding="utf-8")
            before = sorted(p.name for p in target.rglob("*"))
            run_update(target, dry_run=True)
            after = sorted(p.name for p in target.rglob("*"))
            self.assertEqual(before, after)
            self.assertEqual(edited.read_text(encoding="utf-8"), "LOCAL\n")

    def _make_markerless_pre060(self, target):
        """Simulate a 0.5.0 adoption: a partial file was kit-tracked and markerless."""
        from standards.marker import MARKER_NAME, sha256_file
        agents = target / "AGENTS.md"
        agents.write_text("# AGENTS.md\n\nold markerless 0.5.0 contract\n", encoding="utf-8")
        data = json.loads((target / MARKER_NAME).read_text(encoding="utf-8"))
        data["managed"].pop("AGENTS.md", None)
        data["tracked"]["AGENTS.md"] = sha256_file(agents)  # recorded as untouched kit-tracked
        (target / MARKER_NAME).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return agents

    def test_migrates_untouched_markerless_partial_file(self):
        from standards.managed import find_block
        from standards.marker import read_marker
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            agents = self._make_markerless_pre060(target)
            report = run_update(target)
            self.assertNotIn("AGENTS.md", report["conflicts"])
            self.assertIn("AGENTS.md", report["updated"])
            self.assertIsNotNone(find_block(agents.read_text(encoding="utf-8")))  # now has markers
            m = read_marker(target)
            self.assertIn("AGENTS.md", m["managed"])
            self.assertNotIn("AGENTS.md", m["tracked"])

    def test_edited_markerless_partial_file_is_a_conflict(self):
        from standards.__about__ import __version__
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            self._make_markerless_pre060(target)
            # further hand-edit so it no longer matches the recorded tracked hash
            (target / "AGENTS.md").write_text("# AGENTS.md\n\nUSER HAND-EDITED\n", encoding="utf-8")
            report = run_update(target)
            self.assertIn("AGENTS.md", report["conflicts"])
            self.assertTrue((target / f"AGENTS.md.kit-{__version__}").is_file())
            self.assertIn("USER HAND-EDITED", (target / "AGENTS.md").read_text(encoding="utf-8"))

    def test_no_marker_raises(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                run_update(Path(d))


if __name__ == "__main__":
    unittest.main()


def _age_file(target, rel, text):
    """Make `rel` look like an older kit's untouched copy: new content, matching recorded hash."""
    from standards.marker import MARKER_NAME, sha256_file
    (target / rel).write_text(text, encoding="utf-8")
    marker_path = target / MARKER_NAME
    data = json.loads(marker_path.read_text(encoding="utf-8"))
    data["tracked"][rel] = sha256_file(target / rel)
    marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class UpdateDiffTests(unittest.TestCase):
    def test_diff_shows_an_updated_file_without_writing_it(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            _age_file(target, "docs/STANDARDS.md", "OLD KIT LINE\n")
            diffs = {}
            report = run_update(target, dry_run=True, diffs=diffs)
            self.assertIn("docs/STANDARDS.md", report["updated"])
            diff = diffs["docs/STANDARDS.md"]
            self.assertIn("--- a/docs/STANDARDS.md", diff)
            self.assertIn("+++ b/docs/STANDARDS.md", diff)
            self.assertIn("-OLD KIT LINE", diff)
            self.assertEqual((target / "docs/STANDARDS.md").read_text(encoding="utf-8"),
                             "OLD KIT LINE\n")

    def test_diff_shows_only_the_managed_block_change_for_a_spliced_file(self):
        from standards.managed import block_hash
        from standards.marker import MARKER_NAME
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            agents = target / "AGENTS.md"
            text = agents.read_text(encoding="utf-8").replace(
                "## Canonical reading order", "## Old reading order", 1)
            text += "\nLOCAL NOTES STAY\n"
            agents.write_text(text, encoding="utf-8")
            marker_path = target / MARKER_NAME
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            data["managed"]["AGENTS.md"] = block_hash(text)
            marker_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            diffs = {}
            report = run_update(target, dry_run=True, diffs=diffs)
            self.assertIn("AGENTS.md", report["spliced"])
            diff = diffs["AGENTS.md"]
            self.assertIn("-## Old reading order", diff)
            self.assertIn("+## Canonical reading order", diff)
            self.assertNotIn("LOCAL NOTES STAY", "".join(
                ln for ln in diff.splitlines(keepends=True) if ln[:1] in "+-"))

    def test_diff_shows_an_added_file_against_dev_null(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            (target / "docs/STANDARDS.md").unlink()
            diffs = {}
            run_update(target, dry_run=True, diffs=diffs)
            self.assertIn("--- /dev/null", diffs["docs/STANDARDS.md"])
            self.assertFalse((target / "docs/STANDARDS.md").exists())

    def test_diff_shows_a_conflict_as_your_file_against_the_kit(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            (target / "docs/STANDARDS.md").write_text("MY EDIT\n", encoding="utf-8")
            diffs = {}
            report = run_update(target, dry_run=True, diffs=diffs)
            self.assertIn("docs/STANDARDS.md", report["conflicts"])
            self.assertIn("-MY EDIT", diffs["docs/STANDARDS.md"])

    def test_unchanged_files_have_no_diff(self):
        from standards.update import run_update
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            _adopt(target)
            diffs = {}
            report = run_update(target, dry_run=True, diffs=diffs)
            for rel in report["unchanged"]:
                self.assertNotIn(rel, diffs)
