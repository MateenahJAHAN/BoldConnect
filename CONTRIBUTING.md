# Contributing to Synapse

Thanks for your interest in improving Synapse.

## Quick start
1. Fork the repo and create a branch.
2. Install dev dependencies:
   - `python3 -m pip install -r requirements-dev.txt`
3. Run tests:
   - `python3 -m pytest`
   - `python3 scripts/mcp_smoke_test.py`
4. If you have an Anthropic API key, run:
   - `python3 scripts/anthropic_haiku_test.py`

## Development tips
- Keep changes focused and small.
- Update documentation when behavior changes.
- Add tests for new features or fixes.

## Pull requests
- Include a clear summary and testing notes.
- Make sure CI is green before requesting review.
