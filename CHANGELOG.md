# Changelog

## [1.0.0] - 2026-12-26
- Upgrade to production-ready v1.0.0 standards
- Fix skill-manifest.json version and module count mismatch
- Polish SKILL.md frontmatter grammar and casing
- Remove empty .gitkeep placeholder folders
- Harden validate_pack.py: CRLF fix, strict frontmatter parsing, duplicate error fix, SHA-256 parity check, manifest validation, link validation
- Upgrade new_project.py: clean error handling, template copying
- Add smoke tests (tests/test_smoke.py)
- Add GitHub Actions CI workflow (matrix Ubuntu/Windows, Python 3.12)
- Add global installers (install-global-unix.sh, install-global-windows.ps1)
- Fix README.md and README_BN.md: model IDs, structure tree, links, CI snippet
- Add MIT LICENSE, CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md
- Add issue templates and PR template
- Update Repository Structure tree

## 0.1.0
- Initial single-master-skill package.
- Added internal specialist reference playbooks.
- Added project brief, delivery report, decision log, and validator.
