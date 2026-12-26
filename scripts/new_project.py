#!/usr/bin/env python3
"""Create a small workspace scaffold for AI Coding Agent Studio."""
from pathlib import Path
import argparse, shutil, sys

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "ai-coding-agent-studio" / "templates"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("name", help="Project folder name")
    p.add_argument("--output", default=".", help="Output directory (default: current)")
    args = p.parse_args()

    name = args.name.strip()
    output = Path(args.output).resolve()

    # Reject empty names
    if not name:
        p.error("project name must not be empty")

    # Reject "." and ".."
    safe = Path(name)
    if safe.name in (".", ".."):
        p.error(f"project name '{name}' is not allowed")

    # Reject absolute paths
    if safe.is_absolute():
        p.error("project name must be a relative folder name")

    # Reject nested paths (e.g. "path/to/project" or "..")
    if ".." in safe.parts or safe.name != safe.parts[-1]:
        p.error("project name must be a simple folder name without sub-paths")

    root = output / safe.name
    if root.exists():
        print(f"Error: directory '{root}' already exists", file=sys.stderr)
        sys.exit(1)

    # Create project directory
    root.mkdir(parents=True)

    # Create standard subdirectories
    for d in ["docs", "src", "tests", "artifacts"]:
        (root / d).mkdir()

    # Copy templates into docs/
    docs_dir = root / "docs"
    docs_dir.mkdir(exist_ok=True)
    for tmpl in ["project-brief.yaml", "decision-log.md", "delivery-report.md"]:
        src = TEMPLATES_DIR / tmpl
        if src.is_file():
            shutil.copy2(src, docs_dir / tmpl)
        else:
            print(f"Warning: template {tmpl} not found, skipping", file=sys.stderr)

    # Create README.md
    (root / "README.md").write_text(f"# {safe.name}\n\nProject created with ai-coding-agent-studio.\n", encoding="utf-8")

    print(root)


if __name__ == "__main__":
    main()