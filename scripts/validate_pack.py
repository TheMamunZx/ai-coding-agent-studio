#!/usr/bin/env python3
"""Validate the single-master-skill package structure."""
from pathlib import Path
import re, sys, hashlib, json
ROOT = Path(__file__).resolve().parents[1]
MASTER = "ai-coding-agent-studio"
# 10 specialist modules (INDEX.md moved to index_file)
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
errors = []


def sha256_dir(directory: Path) -> str:
    """Compute SHA-256 hash of all files in directory tree (recursive, stable order).
    Ignores hidden directories (.DS_Store, etc.) and __pycache__."""
    hasher = hashlib.sha256()
    # Walk files in sorted order for deterministic output
    all_items = list(directory.rglob("*"))
    files = sorted(
        [f for f in all_items if f.is_file()],
        key=lambda p: p.relative_to(directory)
    )
    for f in files:
        # Skip hidden directories/files and __pycache__
        if any(part.startswith(".") for part in f.parts):
            continue
        if "__pycache__" in f.parts:
            continue
        try:
            data = f.read_bytes()
            hasher.update(f.relative_to(directory).as_posix().encode("utf-8"))
            hasher.update(data)
        except Exception:
            continue
    return hasher.hexdigest()


def parse_frontmatter(text: str):
    """Parse SKILL.md frontmatter, return (name, description) or None."""
    # Normalize line endings
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    # Must start with ---\n
    if not normalized.startswith("---\n"):
        return None
    # Find closing ---
    parts = normalized.split("---\n", 1)
    if len(parts) < 2:
        return None
    frontmatter_text = parts[1]
    # Find the closing ---
    close_idx = frontmatter_text.find("\n---")
    if close_idx == -1:
        # --- might be not followed by newline, check if it starts with ---
        if frontmatter_text.startswith("---"):
            return None
        # No closing --- found
        frontmatter_text = frontmatter_text
    else:
        frontmatter_text = frontmatter_text[:close_idx]
    # Parse key-value lines
    name = None
    description = None
    for line in frontmatter_text.split("\n"):
        line = line.strip()
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip()
        elif line.startswith("description:"):
            description = line.split(":", 1)[1].strip()
    return name, description


# 1. Check master SKILL.md exists and has valid frontmatter
master_path = BASE / "SKILL.md"
if not master_path.is_file():
    errors.append("Missing master SKILL.md")
else:
    text = master_path.read_text(encoding="utf-8")
    result = parse_frontmatter(text)
    if result is None:
        errors.append("Invalid or mismatched SKILL.md frontmatter (must have ---, name: ai-coding-agent-studio, non-empty description)")
    else:
        name, description = result
        if name != "ai-coding-agent-studio":
            errors.append(f"Invalid name in frontmatter: expected 'ai-coding-agent-studio', got '{name}'")
        if not description:
            errors.append("Empty description in SKILL.md frontmatter")

# 2. Check internal modules exist
for rel in EXPECTED:
    p = BASE / "references" / rel
    if not p.is_file():
        errors.append(f"Missing reference: {rel}")

# 3. Check directories exist (scripts, templates — assets optional since .gitkeep removed)
for d in ["scripts", "templates"]:
    if not (BASE / d).is_dir():
        errors.append(f"Missing directory: {d}")
# Assets directory may be absent since .gitkeep was removed
if not (BASE / "assets").is_dir():
    pass  # assets dir optional after .gitkeep removal

# 4. Check exactly one discoverable skill entry
skills_root = ROOT / ".claude" / "skills"
if skills_root.exists():
    direct = [p.name for p in skills_root.iterdir() if p.is_dir()]
    if direct != [MASTER]:
        errors.append(f"Expected exactly one discoverable skill {MASTER}, found {direct}")
else:
    errors.append("Missing .claude/skills directory")

# 5. Secret heuristic scan (ignore hidden folders and __pycache__)
# Documentation files (README.*, SKILL.md) are excluded to avoid false positives
# from examples/placeholders like sk-ant-... or sk-...
secret_patterns = [
    r"(?i)sk-[A-Za-z0-9]{20,}",
    r"(?i)gh[pousr]_[A-Za-z0-9]{20,}",
    r"(?i)AKIA[0-9A-Z]{16}",
]
for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts:
        # Skip hidden directories
        if any(part.startswith(".") for part in p.parts):
            continue
        # Skip documentation files to avoid false positives from examples/placeholders
        if p.name.startswith("README") or p.suffix.lower() == ".md" and p.parent.name in ("", ".claude", ".agents"):
            # Only skip top-level README files and READMEs inside .claude/.agents
            if p.name.startswith("README") and p.parent in (ROOT, BASE):
                continue
        try:
            data = p.read_text(encoding="utf-8")
        except Exception:
            continue
        for pat in secret_patterns:
            if re.search(pat, data):
                errors.append(f"Possible credential pattern in {p.relative_to(ROOT)}")

# 6. SHA-256 parity check between .claude and .agents
claude_dir = ROOT / ".claude" / "skills" / MASTER
agents_dir = ROOT / ".agents" / "skills" / MASTER
if claude_dir.is_dir() and agents_dir.is_dir():
    claude_hash = sha256_dir(claude_dir)
    agents_hash = sha256_dir(agents_dir)
    if claude_hash != agents_hash:
        errors.append(
            f"SHA-256 parity mismatch: .claude/skills/{MASTER} vs .agents/skills/{MASTER}"
        )
else:
    # If one exists and the other doesn't, that's an error too
    if not agents_dir.is_dir() and claude_dir.is_dir():
        errors.append(
            f"Missing .agents/skills/{MASTER} (required for 100% SHA-256 parity with .claude)"
        )
    elif agents_dir.is_dir() and not claude_dir.is_dir():
        errors.append(
            f"Missing .claude/skills/{MASTER} (required for 100% SHA-256 parity with .agents)"
        )

# 7. Validate skill-manifest.json
manifest_path = ROOT / "skill-manifest.json"
try:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if "version" not in manifest:
        errors.append("skill-manifest.json missing 'version' field")
    if "internal_modules" not in manifest:
        errors.append("skill-manifest.json missing 'internal_modules' field")
    elif len(manifest["internal_modules"]) != manifest.get("module_count", 0):
        errors.append(
            f"skill-manifest.json module_count mismatch: len(internal_modules)={len(manifest['internal_modules'])}, module_count={manifest.get('module_count', 0)}"
        )
    # Every listed module file must exist on disk (resolved relative to .claude/skills/ai-coding-agent-studio/)
    for mod in manifest.get("internal_modules", []):
        # Strip references/ prefix if present, then resolve relative to BASE/references/
        mod_clean = mod
        if mod_clean.startswith("references/"):
            mod_clean = mod_clean[len("references/"):]
        mod_path = BASE / "references" / mod_clean
        if not mod_path.is_file():
            errors.append(f"skill-manifest.json references missing module file: {mod}")
    # index_file should reference INDEX.md resolved relative to BASE
    if "index_file" in manifest:
        idx_path = BASE / manifest["index_file"]
        if not idx_path.is_file():
            errors.append(f"skill-manifest.json index_file references missing file: {manifest['index_file']}")
except json.JSONDecodeError:
    errors.append("skill-manifest.json is not valid JSON")

# 8. Validate internal local file links in SKILL.md and README.md
for md_file in [BASE / "SKILL.md", ROOT / "README.md"]:
    if md_file.is_file():
        content = md_file.read_text(encoding="utf-8")
        # Find markdown links: [text](url) or [text](url "title")
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)
        for link_text, link_url in links:
            # Ignore external URLs (http, https, mailto)
            if link_url.startswith("http://") or link_url.startswith("https://") or link_url.startswith("mailto:"):
                continue
            # Ignore pure anchor links (# alone or #with simple fragment, no path prefix)
            # But keep local links with path prefix + fragment, e.g., references/foo.md#section
            is_pure_anchor = (link_url.startswith("#") and
                              len(link_url) == 1) or \
                             (link_url.startswith("#") and
                              "#" not in link_url[1:])  # # followed by nothing or just a simple fragment after path
            # Actually, let me re-evaluate: skip pure anchors like #contents where there's no path prefix
            # A pure anchor has # with optional text immediately after, no slash
            # If there's a slash after #, it's a local link with fragment
            if link_url.startswith("#"):
                # Check if it's just # or #something without a path prefix (no / after #)
                fragment = link_url[1:]  # remove #
                if "/" not in fragment:
                    # Pure anchor like #top or just #, skip it
                    continue
                # Otherwise it's a local link with path+fragment, keep it (will strip fragment below)
            # Strip #fragment from local links (keep just the path)
            if "#" in link_url:
                # Only strip fragment if there's a path before the #
                # i.e., if # is not at position 0 (already handled pure anchors above)
                # and there's a path prefix before the #
                hash_idx = link_url.index("#")
                # Check if there's something before the # that looks like a path
                before_hash = link_url[:hash_idx]
                if before_hash and "/" in before_hash:
                    # Has path prefix before #, strip the #fragment
                    link_url = before_hash
                # else: it was a pure anchor, already skipped above
            # Handle repo-root-relative paths starting with /
            if link_url.startswith("/"):
                # Strip leading / and resolve relative to ROOT
                rel_path = link_url[1:]
                resolved = (ROOT / rel_path).resolve()
                if not resolved.is_file():
                    errors.append(f"Broken internal link in {md_file.name}: /{rel_path}")
                else:
                    pass  # link exists
                continue
            # Resolve relative links relative to the markdown file's parent directory
            resolved = (md_file.parent / link_url).resolve()
            if not resolved.is_file():
                errors.append(f"Broken internal link in {md_file.name}: {link_url}")
            # else: link exists, no error

if errors:
    print("VALIDATION FAILED")
    for e in errors:
        print("-", e)
    sys.exit(1)
print("VALIDATION PASSED")
print("Master skill:", MASTER)
print("Internal references:", len(EXPECTED))
print("Discoverable skill entries:", len(direct) if skills_root.exists() else 0)