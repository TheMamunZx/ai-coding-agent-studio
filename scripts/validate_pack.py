#!/usr/bin/env python3
"""Validate the single-master-skill package structure."""
from pathlib import Path
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MASTER = "ai-coding-agent-studio"
# 10 specialist modules (INDEX.md tracked via index_file)
EXPECTED = [
    "ai-agent-architect.md",
    "coding-agent-engineer.md",
    "mcp-server-engineer.md",
    "function-calling-engineer.md",
    "multi-agent-engineer.md",
    "agent-memory-engineer.md",
    "codebase-intelligence.md",
    "human-centered-product-design.md",
    "design-quality-critic.md",
    "product-experience-engineer.md",
]
BASE = ROOT / ".claude" / "skills" / MASTER
AGENTS_BASE = ROOT / ".agents" / "skills" / MASTER
THIS_FILE = Path(__file__).resolve()

SECRET_PATTERNS = [
    r"(?i)sk-[A-Za-z0-9]{20,}",
    r"(?i)gh[pousr]_[A-Za-z0-9]{20,}",
    r"(?i)AKIA[0-9A-Z]{16}",
]
PLACEHOLDER_RE = re.compile(
    r"(?i)(?:xxx|your|example|placeholder|dummy|fake|redacted|sample)"
)
README_FILENAMES = {"README.md", "README_BN.md"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")


def normalize_bytes(data: bytes) -> bytes:
    """Normalize CRLF/CR line endings to LF for cross-platform hashing."""
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def collect_dir_hashes(directory: Path) -> dict[str, str]:
    """Return {relative_posix_path: sha256_hex} for real files in directory.

    Skips __pycache__ and hidden files/directories relative to `directory`
    (so parent dirs like `.claude` and `.agents` are NOT skipped).
    """
    hashes: dict[str, str] = {}
    for item in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix()):
        if not item.is_file():
            continue
        rel = item.relative_to(directory)
        if "__pycache__" in rel.parts:
            continue
        if any(part.startswith(".") for part in rel.parts):
            continue
        normalized = normalize_bytes(item.read_bytes())
        hashes[rel.as_posix()] = hashlib.sha256(normalized).hexdigest()
    return hashes


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1].strip()
    return value


def parse_frontmatter(text: str) -> tuple[str | None, str | None] | None:
    """Parse SKILL.md YAML frontmatter, returning (name, description) or None."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.startswith("\ufeff"):
        return None
    if not normalized.startswith("---\n"):
        return None
    rest = normalized[4:]
    close_match = re.search(r"(?m)^---[ \t]*$", rest)
    if close_match is None:
        return None
    frontmatter_text = rest[: close_match.start()]
    name: str | None = None
    description: str | None = None
    for line in frontmatter_text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("name:"):
            name = _strip_quotes(stripped.split(":", 1)[1].strip())
        elif stripped.startswith("description:"):
            description = _strip_quotes(stripped.split(":", 1)[1].strip())
    return name, description


def strip_code_spans(content: str) -> str:
    """Remove fenced code blocks and inline code spans before link extraction."""
    kept_lines: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in content.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not in_fence:
            open_match = FENCE_OPEN_RE.match(line)
            if open_match:
                marker = open_match.group(1)
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            kept_lines.append(line)
        else:
            close_pattern = rf"^[ \t]*{re.escape(fence_char)}{{{fence_len},}}[ \t]*$"
            if re.match(close_pattern, line):
                in_fence = False
                fence_char = ""
                fence_len = 0

    without_fences = "\n".join(kept_lines)
    return INLINE_CODE_RE.sub("", without_fences)


def extract_link_target(raw_target: str) -> str:
    """Normalize a raw markdown link target (angle brackets, optional title)."""
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")].strip()
    title_match = re.match(r'^(\S+)\s+["\'].*["\']\s*$', target)
    if title_match:
        return title_match.group(1)
    return target


def main() -> int:
    errors: list[str] = []

    # 1. Check master SKILL.md exists and has valid frontmatter
    master_path = BASE / "SKILL.md"
    if not master_path.is_file():
        errors.append("Missing master SKILL.md")
    else:
        text = master_path.read_text(encoding="utf-8")
        result = parse_frontmatter(text)
        if result is None:
            errors.append(
                "Invalid SKILL.md frontmatter (must start with ---, close with ---, no BOM)"
            )
        else:
            name, description = result
            if name != MASTER:
                errors.append(
                    f"Invalid name in SKILL.md frontmatter: expected '{MASTER}', got '{name}'"
                )
            if not description:
                errors.append("Empty description in SKILL.md frontmatter")

    # 2. Check internal specialist modules exist
    for rel in EXPECTED:
        p = BASE / "references" / rel
        if not p.is_file():
            errors.append(f"Missing reference: references/{rel}")

    # 3. Check tracked directories exist (scripts/ and assets/ are optional since Git omits empty dirs)
    for d in ["references", "templates"]:
        if not (BASE / d).is_dir():
            errors.append(f"Missing directory: {d}")

    # 4. Check exactly one discoverable skill entry under .claude/skills
    skills_root = ROOT / ".claude" / "skills"
    direct: list[str] = []
    if skills_root.is_dir():
        direct = sorted(p.name for p in skills_root.iterdir() if p.is_dir())
        if direct != [MASTER]:
            errors.append(
                f"Expected exactly one discoverable skill '{MASTER}', found {direct}"
            )
    else:
        errors.append("Missing .claude/skills directory")

    # 5. Secret heuristic scan (skip hidden repo dirs, __pycache__, this script, and tests/)
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if p.resolve() == THIS_FILE:
            continue
        rel = p.relative_to(ROOT)
        rel_parts = rel.parts
        if ".git" in rel_parts or "__pycache__" in rel_parts:
            continue
        if any(part.startswith(".") for part in rel_parts):
            continue
        if rel_parts and rel_parts[0] == "tests":
            continue
        try:
            data = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        is_readme = rel.name in README_FILENAMES
        for pat in SECRET_PATTERNS:
            for match in re.finditer(pat, data):
                if is_readme and PLACEHOLDER_RE.search(match.group(0)):
                    continue
                errors.append(f"Possible credential pattern in {rel.as_posix()}")
                break

    # 6. Normalized SHA-256 parity check between .claude and .agents
    claude_files: dict[str, str] = {}
    if BASE.is_dir() and AGENTS_BASE.is_dir():
        claude_files = collect_dir_hashes(BASE)
        agents_files = collect_dir_hashes(AGENTS_BASE)
        if not claude_files:
            errors.append(f"No files found in .claude/skills/{MASTER}")
        if not agents_files:
            errors.append(f"No files found in .agents/skills/{MASTER}")
        only_claude = sorted(set(claude_files) - set(agents_files))
        only_agents = sorted(set(agents_files) - set(claude_files))
        mismatched = sorted(
            k for k in set(claude_files) & set(agents_files) if claude_files[k] != agents_files[k]
        )
        for rel_path in only_claude:
            errors.append(f"Parity mismatch: only in .claude/skills/{MASTER}/{rel_path}")
        for rel_path in only_agents:
            errors.append(f"Parity mismatch: only in .agents/skills/{MASTER}/{rel_path}")
        for rel_path in mismatched:
            errors.append(
                f"Parity mismatch: content differs for {rel_path}"
            )
    else:
        if BASE.is_dir() and not AGENTS_BASE.is_dir():
            errors.append(
                f"Missing .agents/skills/{MASTER} (required for parity with .claude)"
            )
        elif AGENTS_BASE.is_dir() and not BASE.is_dir():
            errors.append(
                f"Missing .claude/skills/{MASTER} (required for parity with .agents)"
            )

    # 7. Validate skill-manifest.json
    manifest_path = ROOT / "skill-manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"skill-manifest.json could not be loaded: {exc}")
    else:
        if "version" not in manifest:
            errors.append("skill-manifest.json missing 'version' field")
        modules = manifest.get("internal_modules")
        if not isinstance(modules, list):
            errors.append("skill-manifest.json missing or invalid 'internal_modules' list")
        else:
            expected_count = manifest.get("module_count", 0)
            if len(modules) != expected_count:
                errors.append(
                    f"skill-manifest.json module_count mismatch: "
                    f"len(internal_modules)={len(modules)}, module_count={expected_count}"
                )
            for mod in modules:
                if not isinstance(mod, str) or not mod.strip():
                    errors.append(f"skill-manifest.json has invalid module entry: {mod!r}")
                    continue
                mod_rel = mod.lstrip("/")
                if mod_rel.startswith("references/"):
                    mod_path = BASE / mod_rel
                else:
                    mod_path = BASE / "references" / mod_rel
                if not mod_path.is_file():
                    errors.append(
                        f"skill-manifest.json references missing module file: {mod}"
                    )
        if "index_file" in manifest:
            idx = manifest["index_file"]
            if not isinstance(idx, str) or not idx.strip():
                errors.append(f"skill-manifest.json has invalid index_file: {idx!r}")
            else:
                idx_path = BASE / idx.lstrip("/")
                if not idx_path.is_file():
                    errors.append(
                        f"skill-manifest.json index_file references missing file: {idx}"
                    )

    # 8. Validate local markdown links in SKILL.md and README.md
    for md_file in [BASE / "SKILL.md", ROOT / "README.md"]:
        if not md_file.is_file():
            continue
        content = strip_code_spans(md_file.read_text(encoding="utf-8"))
        for raw_target in LINK_RE.findall(content):
            target = extract_link_target(raw_target)
            if not target:
                continue
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0].strip()
            if not target:
                continue
            if target.startswith("/"):
                resolved = (ROOT / target.lstrip("/")).resolve()
            else:
                resolved = (md_file.parent / target).resolve()
            if not resolved.exists():
                errors.append(
                    f"Broken internal link in {md_file.relative_to(ROOT).as_posix()}: {raw_target.strip()}"
                )

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1

    print(
        f"OK: {MASTER} validated "
        f"({len(EXPECTED)} internal references, "
        f"{len(claude_files)} parity-checked files, "
        f"{len(direct)} discoverable skill)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
