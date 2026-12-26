# Contributing to ai-coding-agent-studio

We love contributions! Please see the [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute.

## Development Workflow

1. Follow the [Code of Conduct](CODE_OF_CONDUCT.md)
2. Run `python scripts/validate_pack.py` to verify the package structure
3. Run `python -m unittest discover -s tests -v` to run tests
4. Add or update tests for new capabilities
5. Update the CHANGELOG.md for significant changes
6. Submit a Pull Request

## Guidelines

- Keep changes focused on real bugs, contract integrity, CI, and release hygiene
- Maintain Python stdlib-only (zero pip dependencies) for scripts
- Follow the existing code style and conventions
- Ensure SHA-256 parity between `.claude/skills/` and `.agents/skills/`
- Update `skill-manifest.json` when adding or removing modules