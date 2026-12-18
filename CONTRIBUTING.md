# Contributing to Listen2Chat

Thank you for contributing to Listen2Chat! Please follow these guidelines to keep the architecture, privacy invariants, and commit history clean.

## Engineering Rules

1. **Synthetic Data Only**: Never commit real personal chat messages, API keys, service account JSON files, or provider credentials.
2. **Preserve ADRs**: Significant architectural changes must be documented via a new or revised ADR in `docs/adr/` rather than silently overwriting prior decisions.
3. **Never Bypass `RedactedLogger`**: Do not use raw `print()`, `logging.info(text)`, or `android.util.Log` with user-supplied content or raw exception strings.
4. **Keep Commits Atomic**: Use Conventional Commits (`feat`, `fix`, `docs`, `test`, `chore`, `ci`) scoped to the affected component (e.g., `feat(backend): ...`, `test(spike2): ...`).

## Running Checks Before Submitting

```bash
# Run backend + experiment test suites
pytest -v

# Verify Spike 1 dry-run benchmark
python experiments/g3-spike1-translation/run_spike1_benchmark.py --dry-run
```
