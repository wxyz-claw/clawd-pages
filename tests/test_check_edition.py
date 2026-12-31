"""Run the publication commands against a disposable repository."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "x-digest/check_edition.py"
SLOT = "digest-2030-01-01-1200.html"
PAGE = '<html>@example https://site.example/home/article</html>'


class Edition(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "x-digest"
        self.folder.mkdir()
        shutil.copy(SCRIPT, self.folder)
        self.git("init", "-q")
        self.git("add", "x-digest/check_edition.py")
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
        for name, text in {SLOT: PAGE, "index.html": PAGE, "_latest_filename.txt": SLOT,
                           "archive.html": f'<a href="{SLOT}">edition</a>',
                           "digest.json": '{"sections":[{"metrics":{"bookmarks":3}}]}'}.items():
            (self.folder / name).write_text(text)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root)

    def check(self, *args, error=None):
        run = subprocess.run([sys.executable, "x-digest/check_edition.py", SLOT, *args],
                             cwd=self.root, capture_output=True, text=True)
        self.assertEqual(run.returncode, int(error is not None))
        if error:
            self.assertIn(error, run.stderr)
            self.assertNotIn("fixture-private", run.stdout + run.stderr)

    def test_public_edition_and_unrelated_staged_file(self):
        self.check()
        self.assertFalse(self.git("diff", "--cached", "--name-only"))
        self.git("add", "x-digest")
        self.check("--staged")
        (self.root / "run.log").write_text("synthetic")
        self.git("add", "run.log")
        self.check("--staged", error="unexpected staged set")
        self.check(error="unexpected staged set")

    def test_staged_snapshot_is_checked_even_after_disk_cleanup(self):
        page = self.folder / SLOT
        page.write_text('<img alt="fixture-private&#64;example.invalid">')
        self.git("add", "x-digest")
        page.write_text(PAGE)
        self.check("--staged", error="contact")

    def test_encoded_metadata_paths_and_mismatched_pages(self):
        for value, error in [('{"sections":[],"sections":[{}]}', "malformed"),
                             (r'{"sections":[{"\u0072eader_id":"fixture-private"}]}', "private field"),
                             (r'{"sections":["%2FUsers%2Ffixture-private%2Ffile"]}', "local path")]:
            (self.folder / "digest.json").write_text(value)
            self.check(error=error)
        (self.folder / "digest.json").write_text('{"sections":[{}]}')
        (self.folder / SLOT).write_text("wrong")
        self.check(error="mismatch")
