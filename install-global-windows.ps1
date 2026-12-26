#!/usr/bin/env pwsh
# Install ai-coding-agent-studio as a global skill for Claude Code, OpenCode, Codex, and Antigravity.

$ErrorActionPreference = "Stop"

$SKILL_NAME = "ai-coding-agent-studio"
$SCRIPT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Definition
$REPO_ROOT = Split-Path -Parent $SCRIPT_DIR

# Target directories for different runtimes
$targets = @{
    "Claude Code" = "$env:HOME/.claude/skills"
    "OpenCode" = "$env:HOME/.opencode/skills"
    "Codex" = "$env:HOME/.codex/skills"
    "Antigravity" = "$env:HOME/.antigravity/skills"
}

foreach ($targetName in $targets.Keys) {
    $targetDir = $targets[$targetName]
    Write-Host "Installing $SKILL_NAME for $targetName to $targetDir ..."

    if (-Not (Test-Path $targetDir)) {
        mkdir -Path $targetDir | Out-Null
    }

    # Copy the entire skill directory (excluding .git)
    $srcPath = Join-Path $REPO_ROOT ".claude\skills\$SKILL_NAME"
    $dstPath = Join-Path $targetDir $SKILL_NAME

    if (Test-Path $srcPath) {
        Copy-Item -Recurse -Path $srcPath -Destination $dstPath -Exclude .git\* | Out-Null
        Write-Host "  -> Installed to $dstPath"
    } else {
        Write-Warning "Source skill directory not found: $srcPath"
    }
}

Write-Host "Installation complete. Skill is now available across supported runtimes."