# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown-it-py==4.3.0", "mdit-py-plugins==0.7.0", "pygments==2.21.0"]
# ///
"""Run with uv run tests/test_sites.py. Uses real builds in temporary repos."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPT = SKILL / "scripts" / "sites.sh"


class SitesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.child = "labs/child/index.html"
        self.source("labs/child/README.md", "# Child\n\nChild content.\n")
        self.source("README.md", f"# Root\n\n[Child]({self.child})\n")
        self.source("sites.txt", f"labs/child {self.child}\n. index.html\n")

    def source(self, name: str, content: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_sites(
        self, *args: str, script: Path = SCRIPT
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(script), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def build(self, script: Path = SCRIPT) -> None:
        run = self.run_sites(script=script)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        for output in [self.child, "index.html"]:
            self.assertTrue(
                (self.root / output).read_text("utf-8").startswith("<!doctype html>")
            )

    def assert_no_temps(self) -> None:
        self.assertEqual(list(self.root.rglob(".check-*")), [])

    def test_builds_every_site_in_order(self) -> None:
        self.build()
        html = (self.root / "index.html").read_text("utf-8")
        self.assertIn(f'href="{self.child}"', html)

    def test_check_is_silent_and_preserves_outputs(self) -> None:
        self.build()
        before = {
            output: (self.root / output).stat().st_mtime_ns
            for output in [self.child, "index.html"]
        }
        run = self.run_sites("--check")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, "")
        self.assertEqual(run.stderr, "")
        for output, modified in before.items():
            self.assertEqual((self.root / output).stat().st_mtime_ns, modified)
        self.assert_no_temps()

    @unittest.skipUnless(shutil.which("d2"), "d2 CLI not installed")
    def test_check_is_silent_when_a_page_has_a_diagram(self) -> None:
        # The builder reports each page's diagram count on stderr.
        self.source("labs/child/README.md", "# Child\n\n```d2\na -> b\n```\n")
        self.build()
        run = self.run_sites("--check")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout + run.stderr, "")

    def test_changed_source_reports_only_stale_site(self) -> None:
        self.build()
        output = self.root / "index.html"
        before = output.read_bytes()
        self.source("README.md", f"# Root\n\nChanged line. [Child]({self.child})\n")
        run = self.run_sites("--check")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout, "stale: index.html\n")
        self.assertEqual(output.read_bytes(), before)
        self.assert_no_temps()

    def test_missing_output_is_stale(self) -> None:
        self.build()
        (self.root / "index.html").unlink()
        run = self.run_sites("--check")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout, "stale: index.html\n")
        self.assertFalse((self.root / "index.html").exists())
        self.assert_no_temps()

    def test_failed_check_removes_temp_and_preserves_output(self) -> None:
        self.build()
        output = self.root / "index.html"
        before = output.read_bytes()
        self.source(".check-index.html", "Previous interrupted check\n")
        self.source("README.md", "# Root\n\n[Broken](missing.html)\n")
        run = self.run_sites("--check")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("missing.html", run.stderr)
        self.assertEqual(output.read_bytes(), before)
        self.assert_no_temps()

    def test_missing_sites_file(self) -> None:
        (self.root / "sites.txt").unlink()
        run = self.run_sites()
        self.assertEqual(run.returncode, 2)
        self.assertIn("sites.txt", run.stderr)

    def test_unknown_argument(self) -> None:
        run = self.run_sites("--unknown")
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stderr, "usage: sites.sh [--check]\n")

    def test_comments_blank_lines_and_unterminated_last_line(self) -> None:
        self.source(
            "sites.txt",
            f"# Children first\n\nlabs/child {self.child}\n\n# Root last\n. index.html",
        )
        self.build()

    def test_nested_output_keeps_relative_child_link_in_check(self) -> None:
        self.source("sites.txt", f"labs/child {self.child}\n. public/index.html\n")
        run = self.run_sites()
        self.assertEqual(run.returncode, 0, run.stderr)
        html = (self.root / "public/index.html").read_text("utf-8")
        self.assertIn(f'href="../{self.child}"', html)
        run = self.run_sites("--check")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, "")
        self.assert_no_temps()

    def test_skill_directory_symlink(self) -> None:
        link = self.base / "linked-skill"
        link.symlink_to(SKILL, target_is_directory=True)
        self.build(script=link / "scripts" / "sites.sh")

    def test_relative_and_absolute_script_symlink_chain(self) -> None:
        links = self.base / "links"
        links.mkdir()
        (links / "target").symlink_to(SCRIPT)
        (links / "sites.sh").symlink_to("target")
        self.build(script=links / "sites.sh")


if __name__ == "__main__":
    unittest.main()
