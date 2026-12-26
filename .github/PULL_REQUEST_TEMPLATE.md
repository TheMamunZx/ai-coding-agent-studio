# Pull Request Template

## Description

Please describe the changes you've made and the motivation for this PR.

## Type of Change

Please delete the options that don't apply:

- [ ] Bug fix (non-breaking change which fixes issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update
- [ ] CI/workflow update
- [ ] Refactor

## Checklist

Please check all that apply:

- [ ] I have run `python scripts/validate_pack.py` and all checks pass
- [ ] I have run `python -m unittest discover -s tests -v` and all tests pass
- [ ] My change follows the project's code style and conventions
- [ ] I have updated the CHANGELOG.md if applicable
- [ ] I have updated `skill-manifest.json` if modules were added/removed
- [ ] I have verified SHA-256 parity between `.claude/skills/` and `.agents/skills/`
- [ ] I have added or updated tests as appropriate
- [ ] I have followed the [Code of Conduct](CODE_OF_CONDUCT.md)

## Additional Context

Please add any additional context, screenshots, or motivation here.