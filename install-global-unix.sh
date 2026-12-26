#!/usr/bin/env bash
"""Install ai-coding-agent-studio as a global skill for Claude Code, OpenCode, and other runtimes."""

set -euo pipefail

SKILL_NAME="ai-coding-agent-studio"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Target directories for different runtimes
declare -A TARGETS
TARGETS["Claude Code"]="$HOME/.claude/skills"
TARGETS["OpenCode"]="$HOME/.opencode/skills"
TARGETS["Codex"]="$HOME/.codex/skills"
TARGETS["Antigravity"]="$HOME/.antigravity/skills"

for target_name in "${!TARGETS[@]}"; do
    target_dir="${TARGETS[$target_name]}"
    echo "Installing $SKILL_NAME for $target_name to $target_dir..."
    mkdir -p "$target_dir"
    # Copy the entire skill directory (excluding .git)
    cp -r "$REPO_ROOT/.claude/skills/$SKILL_NAME" "$target_dir/"
    echo "  -> Installed to $target_dir/$SKILL_NAME"
done

echo "Installation complete. Skill is now available across supported runtimes."