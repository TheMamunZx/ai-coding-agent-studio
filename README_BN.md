# AI Coding Agent Studio — বাংলা গাইড

Build capable coding agents with explicit tool contracts, least-privilege access, bounded autonomy, durable context, observable actions, and reliable recovery.

## ব্যবহার (Usage)

Claude Code:
```text
/ai-coding-agent-studio
```

OpenCode:
```text
@ai-coding-agent-studio
```

পfacebookনামে Project-এর বর্তমান ফাইল, নির্দেশনা, Dependencies ও Tools পরীক্ষা করতে হবে। প্রয়োজনীয় Reference Module নিজে নির্বাচন করে Master Skill সম্পূর্ণ Workflow চালাবে।

## গুরুত্বপূর্ণ (Important)

এই Repository AI Model বা API দেয় না। বাইরের Provider, API Key, Tool, Permission, Dependency ও Hardware প্রয়োজন হলে সেগুলো আলাদাভাবে Configure করতে হবে। কাজ সত্যিই Build/Test/Generate না হলে Agent সেটি সম্পন্ন হয়েছে বলে দাবি করতে পারবে না।

## engelsi নির্দেশনা (English Guide)

詳細情報は英語のREADME.mdをご覧ください。
詳細については[README.md](README.md)を参照してください。

## Primary Models (主要モデル)

Anthropic Claude 5.5 Family (Recommended)
- **Opus 5.5** — Most capable, complex reasoning, long context
- **Sonnet 5.5** — Balanced performance and speed
- **Haiku 5.5** — Fast responses, simple tasks

Model IDs (Anthropic provider):
```
claude-3-opus-20240229
claude-3-sonnet-20240229
claude-3-haiku-20240229
```

Other providers (OpenAI, Google, etc.) may have equivalent models. Use the model name that your provider supports.

## Repository Structure (リポジトリの構造)

```
ai-coding-agent-studio/
├── .claude/
│   └── skills/
│       └── ai-coding-agent-studio/
│           ├── SKILL.md                    # Master skill entry point
│           └── references/                 # Internal specialist modules
│               ├── INDEX.md
│               ├── ai-agent-architect.md
│               ├── coding-agent-engineer.md
│               ├── mcp-server-engineer.md
│               ├── function-calling-engineer.md
│               ├── multi-agent-engineer.md
│               ├── agent-memory-engineer.md
│               ├── codebase-intelligence.md
│               ├── human-centered-product-design.md
│               ├── design-quality-critic.md
│               └── product-experience-engineer.md
├── scripts/
│   ├── validate_pack.py                    # Validation script
│   └── new_project.py                      # Scaffold new project
├── tests/
│   └── test_smoke.py                       # Smoke tests
├── .agents/
│   └── skills/
│       └── ai-coding-agent-studio/
│           ├── SKILL.md                    # Mirrors .claude version (SHA-256 parity)
│           └── references/                 # Internal specialist modules
├── .github/
│   └── workflows/
│       └── ci.yml                          # CI/CD pipeline
├── LICENSE                                 # MIT license
├── install-global-unix.sh                  # Unix global installer
├── install-global-windows.ps1              # Windows global installer
├── README.md                               # This file (English)
├── README_BN.md                            # Bengali documentation
├── AGENTS.md                               # Agent operating guide
├── CHANGELOG.md                            # Version history
├── skill-manifest.json                     # Module registry
├── templates/
│   ├── project-brief.yaml
│   ├── decision-log.md
│   └── delivery-report.md
└── .github/ISSUE_TEMPLATE/
    ├── bug_report.yml
    ├── feature_request.yml
    └── PULL_REQUEST_TEMPLATE.md
```

## Quick Start (クイックスタート)

**Prerequisites**
- Compatible agent runtime (Claude Code, OpenCode, or custom)
- Model access (Anthropic Claude 5.5 or equivalent)
- Git for version control
- Python 3.12 for validation scripts and scaffolding

**Basic Usage**
1. Copy `.claude/skills/ai-coding-agent-studio/` to target project
2. Invoke master skill: `/ai-coding-agent-studio` (Claude Code) or `@ai-coding-agent-studio` (OpenCode)
3. Describe agent development task
4. Review loaded modules and execution plan
5. Approve high-risk operations as needed
6. Validate deliverables with provided tests

**Scaffold a New Project**

Run the project scaffolder to create a new agent project template:

```bash
python scripts/new_project.py my-agent-project
```

This creates:
- `my-agent-project/` — project root
- `my-agent-project/docs/project-brief.yaml` — project brief template
- `my-agent-project/docs/decision-log.md` — decision log template
- `my-agent-project/docs/delivery-report.md` — delivery report template
- `my-agent-project/docs/README.md` — auto-generated README
- `my-agent-project/src/` — source code directory
- `my-agent-project/tests/` — test directory
- `my-agent-project/artifacts/` — project artifacts

**Global Installation**

Install the skill globally for all projects:

**Unix / macOS:**
```bash
bash install-global-unix.sh
```

**Windows PowerShell:**
```powershell
.\install-global-windows.ps1
```

This copies the skill to:
- `~/.claude/skills/` (Claude Code)
- `~/.opencode/skills/` (OpenCode)
- And other supported runtimes

**Run Validation**

```bash
python scripts/validate_pack.py
```

Run the smoke test suite:

```bash
python -m unittest discover -s tests -v
```