# Security Policy

## Supported Versions

Use this table to get the supported version of this project and its security update timeline:

| Version | Supported |
|---------|-----------|
| 1.0.0   | :white_check_mark: |

## Reporting Security Issues

Please do **not** report security vulnerabilities via public GitHub issues. Instead, email the security team at security@example.com or report via the [GitHub Security Advisory](https://github.com/TheMamunZx/ai-coding-agent-studio/security/advisories/new).

## What to Report

- Credential leaks (API keys, tokens, passwords in source code)
- Path traversal or command injection vulnerabilities
- Unsafe command execution in agent workflows
- Secrets exposure in generated outputs
- Permission model bypasses

## Response Timeline

- Initial response: Within 48 hours
- Assessment: Within 72 hours
- Patch release: Within 30 days for critical issues

## Temporary Mitigation

Until a patch is released, consider:

- Rotating any exposed credentials
- Reviewing permission levels for agent operations
- Restricting agent runtime access to sensitive directories

## Security Scanning

This project includes the following security checks:

- `scripts/validate_pack.py` secret pattern detection for known credential formats
- Link integrity validation in SKILL.md and README.md
- SHA-256 parity checks between `.claude/skills/` and `.agents/skills/`