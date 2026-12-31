from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import upload_to_github as tool


class RepositoryPreview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Tests")
        self.git("config", "user.email", "tests@example.test")
        self.git("config", "core.autocrlf", "false")
        for name in ("modified", "deleted", "staged", "part"):
            (self.repo / name).write_text("one")
        self.git("add", ".")
        self.git("commit", "-qm", "start")
        (self.repo / "deleted").unlink()
        for name in ("modified", "staged", "part", "有 空格.json", "ignored.log", ".env"):
            (self.repo / name).write_text("two")
        self.git("add", "staged", "part")
        (self.repo / "part").write_text("three")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args])

    def test_no_network_no_prompt_and_byte_identical_index(self):
        index = self.repo / ".git/index"
        before = index.read_bytes()
        head = self.git("rev-parse", "HEAD")
        output = io.StringIO()
        with patch("builtins.input", side_effect=AssertionError), \
             patch.object(tool, "check_for_updates", side_effect=AssertionError), \
             redirect_stdout(output):
            self.assertEqual(0, tool.main(["--dry-run", "--json", "--repo", str(self.repo)]))
        plan, = json.loads(output.getvalue())
        self.assertEqual(plan["staged"], ["part", "staged"])
        self.assertEqual(set(plan["stage"]), {".gitignore", "modified", "part", "有 空格.json"})
        self.assertEqual(plan["partially_staged"], ["part"])
        self.assertEqual(plan["omitted_deletions"], ["deleted"])
        self.assertEqual(set(plan["excluded"]), {"ignored.log", ".env"})
        self.assertEqual(set(plan["commit"]), set(plan["stage"]) | {"staged"})
        self.assertEqual(plan["branch"], "main")
        self.assertEqual(index.read_bytes(), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertFalse((self.repo / ".gitignore").exists())

    def test_all_mode_matches_real_local_stage(self):
        plan = tool.preview(self.repo, upload_all=True)
        self.assertIn("deleted", plan["stage"])
        self.assertFalse(plan["omitted_deletions"])
        (self.repo / ".gitignore").write_text("\n".join(tool.Config.EXCLUDE_FILES))
        self.git("add", "-A")
        expected = self.git("diff", "--cached", "--no-renames", "--name-only", "-z").decode().split("\0")[:-1]
        self.assertEqual(set(plan["commit"]), set(expected))

    def test_multiple_repositories_and_partial_errors(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(1, tool.main(["--dry-run", "--json", "--repo", str(self.repo),
                                          "--repo", str(self.repo / "does-not-exist")]))
        good, bad = json.loads(output.getvalue())
        self.assertEqual(good["branch"], "main")
        self.assertIn("error", bad)

    def test_already_tracked_exclusions_warn_and_do_not_hide_staging(self):
        self.git("add", ".env")
        result = tool.preview(self.repo)
        self.assertIn(".env", result["commit"])
        self.assertIn(".env", result["tracked_exclusions"])

    def test_preview_works_before_first_commit_and_during_detached_head(self):
        new = self.repo / "blank"
        new.mkdir()
        self.git("init", "-q", "-b", "trunk", str(new))
        self.assertEqual(tool.preview(new)["branch"], "trunk")
        self.git("checkout", "--detach", "-q", "HEAD")
        self.assertIsNone(tool.preview(self.repo)["branch"])

    def test_subdirectories_are_read_only(self):
        child = self.repo / "nested"
        child.mkdir()
        self.assertEqual(tool.preview(child)["branch"], "main")
        with patch.object(Path, "cwd", return_value=child), \
             patch("builtins.input", side_effect=AssertionError), \
             patch.object(tool, "update_gitignore", side_effect=AssertionError):
            self.assertFalse(tool.git_upload("test"))

    def test_guard_includes_implicitly_changed_staged_ignore_file(self):
        (self.repo / ".gitignore").write_text("previous\n")
        self.git("add", ".gitignore")
        self.assertIn(".gitignore", tool.preview(self.repo)["partially_staged"])
        before = (self.repo / ".git/index").read_bytes()
        with patch.object(Path, "cwd", return_value=self.repo), \
             patch("builtins.input", return_value="no"), \
             patch.object(tool, "git_add", side_effect=AssertionError):
            self.assertFalse(tool.git_upload("test"))
        self.assertEqual((self.repo / ".git/index").read_bytes(), before)
        self.assertEqual((self.repo / ".gitignore").read_text(), "previous\n")
