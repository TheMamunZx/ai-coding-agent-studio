"""Smoke tests for ai-coding-agent-studio using stdlib unittest only."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATE_SCRIPT = REPO_ROOT / "scripts" / "validate_pack.py"
NEW_PROJECT_SCRIPT = REPO_ROOT / "scripts" / "new_project.py"


class TestValidatePack(unittest.TestCase):
    """Test that scripts/validate_pack.py passes cleanly."""

    def test_validate_pack_passes(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATE_SCRIPT)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"validate_pack.py failed:\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}",
        )
        self.assertIn("OK:", result.stdout)


class TestNewProject(unittest.TestCase):
    """Test scripts/new_project.py scaffolding behavior."""

    def setUp(self):
        self._temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp_dir.cleanup)
        self.tmpdir = Path(self._temp_dir.name)

    def _run_new_project(self, name: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(NEW_PROJECT_SCRIPT), name, "--output", str(self.tmpdir)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )

    def test_new_project_basic(self):
        """Basic new_project.py invocation should create expected dirs and templates."""
        result = self._run_new_project("testproj")
        self.assertEqual(
            result.returncode,
            0,
            f"new_project.py failed:\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}",
        )
        proj_dir = self.tmpdir / "testproj"
        for subdir in ("docs", "src", "tests", "artifacts"):
            self.assertTrue((proj_dir / subdir).is_dir(), f"Missing directory: {subdir}")
        for tmpl in ("project-brief.yaml", "decision-log.md", "delivery-report.md"):
            self.assertTrue((proj_dir / "docs" / tmpl).is_file(), f"Missing template: docs/{tmpl}")
        self.assertTrue((proj_dir / "README.md").is_file(), "Missing README.md")

    def test_new_project_readme_content(self):
        """New project README.md should contain the project name."""
        result = self._run_new_project("myapp")
        self.assertEqual(
            result.returncode,
            0,
            f"new_project.py failed:\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}",
        )
        readme = self.tmpdir / "myapp" / "README.md"
        self.assertIn("myapp", readme.read_text(encoding="utf-8"))

    def test_new_project_empty_name_fails(self):
        """Empty project name should fail cleanly without a traceback."""
        result = self._run_new_project("")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("Traceback", result.stderr)

    def test_new_project_dot_fails(self):
        """Project name '.' should fail with a non-zero exit code."""
        result = self._run_new_project(".")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())

    def test_new_project_dotdot_fails(self):
        """Project name '..' should fail cleanly without a traceback."""
        result = self._run_new_project("..")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("Traceback", result.stderr)

    def test_new_project_existing_dir_fails(self):
        """Existing directory should fail cleanly with a clear error message."""
        (self.tmpdir / "existing").mkdir()
        result = self._run_new_project("existing")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
