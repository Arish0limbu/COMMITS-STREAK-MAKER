import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from commit_tool.cli import main


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Commit Helper Test")
        git(self.root, "config", "user.email", "test@example.invalid")
        (self.root / "seed.txt").write_text("baseline\n", encoding="utf-8")
        git(self.root, "add", "seed.txt")
        git(self.root, "commit", "-qm", "chore: initial fixture")
        self.previous_cwd = Path.cwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self.previous_cwd)
        self.tempdir.cleanup()

    def invoke(self, *args: str):
        output = io.StringIO()
        with patch("sys.argv", ["main.py", *args]), contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = main()
        return code, output.getvalue()

    def test_no_staged_changes_fails_without_commit(self):
        code, output = self.invoke()
        self.assertEqual(code, 1)
        self.assertIn("Nothing is staged", output)
        self.assertEqual(git(self.root, "rev-list", "--count", "HEAD"), "1")

    def test_dry_run_previews_without_committing(self):
        (self.root / "feature.py").write_text("def greet():\n    return 'hello'\n", encoding="utf-8")
        git(self.root, "add", "feature.py")
        code, output = self.invoke("--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("Proposed: feat(python): add feature", output)
        self.assertIn("no commit was created", output)
        self.assertEqual(git(self.root, "rev-list", "--count", "HEAD"), "1")

    def test_real_commit_uses_staged_change_and_keeps_branch(self):
        branch = git(self.root, "branch", "--show-current")
        (self.root / "feature.py").write_text("def greet():\n    return 'hello'\n", encoding="utf-8")
        git(self.root, "add", "feature.py")
        code, output = self.invoke()
        self.assertEqual(code, 0)
        self.assertIn("Success: feat(python): add feature", output)
        self.assertEqual(git(self.root, "rev-list", "--count", "HEAD"), "2")
        self.assertEqual(git(self.root, "branch", "--show-current"), branch)
        self.assertEqual(git(self.root, "show", "--format=", "--name-only", "HEAD"), "feature.py")


if __name__ == "__main__":
    unittest.main()
