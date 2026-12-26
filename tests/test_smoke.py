"""Smoke tests for ai-coding-agent-studio using stdlib unittest only."""
import unittest
import subprocess
import sys
import json
import tempfile
import shutil
from pathlib import Path


class TestValidatePack(unittest.TestCase):
    """Test that scripts/validate_pack.py passes cleanly."""

    def test_validate_pack_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/validate_pack.py"],
            cwd=Path(__file__).parents[2],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"validate_pack.py failed:\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}",
        )


class TestNewProject(unittest.TestCase):
    """Test scripts/new_project.py scaffolding behavior."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.original_cwd = Path.cwd()

    def tearDown(self):
        # Clean up temp dir
        chdir(self.original_cwd)
        if self.tmpdir.exists():
            shutil.rmtree(self.tmpdir)

    def chdir(self, new_dir):
        import os
        os.chdir(new_dir)

    def test_new_project_basic(self):
        """Basic new_project.py invocation should succeed."""
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", "testproj"],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, f"new_project.py failed: {result.stderr}")
        proj_dir = Path(self.tmpdir) / "testproj"
        self.assertTrue(proj_dir.is_dir())
        self.assertTrue((proj_dir / "docs").is_dir())
        self.assertTrue((proj_dir / "docs" / "project-brief.yaml").is_file())
        self.assertTrue((proj_dir / "docs" / "decision-log.md").is_file())
        self.assertTrue((proj_dir / "docs" / "delivery-report.md").is_file())
        self.assertTrue((proj_dir / "README.md").is_file())

    def test_new_project_readme_content(self):
        """New project README.md should contain the project name."""
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", "myapp"],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        readme = Path(self.tmpdir) / "myapp" / "README.md"
        content = readme.read_text(encoding="utf-8")
        self.assertIn("myapp", content)

    def test_new_project_empty_name_fails(self):
        """Empty project name should fail with clear error, no traceback."""
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", ""],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        # Should not contain raw FileExistsError traceback
        self.assertNotIn("FileExistsError", result.stderr)

    def test_new_project_dot_fails(self):
        """Project name "." should fail."""
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", "."],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_new_project_dotdot_fails(self):
        """Project name ".." should fail."""
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", ".."],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_new_project_existing_dir_fails(self):
        """Existing directory should fail with non-zero exit code."""
        # Create the target directory first
        proj_dir = Path(self.tmpdir) / "existing"
        proj_dir.mkdir()
        result = subprocess.run(
            [sys.executable, "scripts/new_project.py", "existing"],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()