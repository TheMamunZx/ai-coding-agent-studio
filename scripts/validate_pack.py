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
    """Compute SHA-256 hash of all files in directory tree (recursive, stable order)."""
    hasher = hashlib.sha256()
    # Walk files in sorted order for deterministic output
    files = sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory))
    for f in files:
        if f.is_file() and not any(part.startswith(".") for part in f.parts) and "__pycache__" not in f.parts:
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
        # --- might be on its own line at start
        if frontmatter_text.startswith("---"):
            return None
        # No closing --- found, take everything until end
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
secret_patterns = [
    r"(?i)sk-[A-Za-z0-9]{20,}",
    r"(?i)gh[pousr]_[A-Za-z0-9]{20,}",
    r"(?i)AKIA[0-9A-Z]{16}",
]
for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts:
        # Skip hidden directories
        if any(part.startswith(".") for part in p.parts):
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
    # Every listed module file must exist on disk
    for mod in manifest.get("internal_modules", []):
        mod_path = BASE / "references" / mod
        if not mod_path.is_file():
            errors.append(f"skill-manifest.json references missing module file: {mod}")
    # index_file should reference INDEX.md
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
            # Check if it's an internal reference (references/ or docs/)
            if link_url.startswith("references/") or link_url.startswith("docs/"):
                target = BASE.parent / link_url if str(md_file).endswith("README.md") else BASE / link_url.lstrip("./")
                # Actually check relative to the file location
                if md_file.name == "SKILL.md":
                    target_path = BASE.parent / link_url
                else:
                    # README.md is at repo root
                    target_path = ROOT / link_url
                # Resolve and check if exists
                resolved = (md_file.parent / link_url).resolve()
                if not resolved.is_file():
                    errors.append(f"Broken internal link in {md_file.name}: {link_url}")

if errors:
    print("VALIDATION FAILED")
    for e in errors:
        print("-", e)
    sys.exit(1)
print("VALIDATION PASSED")
print("Master skill:", MASTER)
print("Internal references:", len(EXPECTED))
print("Discoverable skill entries:", len(direct) if skills_root.exists() else 0)