# Tests

Use Python 3.9 or later and run these commands from the repository root.

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

Unit tests check the exact example reports, missing facts, choice matching, salary units, input errors, required-field ordering and contact-value privacy. Each skill ships trigger phrases and deterministic eval fixtures. Its `prompt.md`, `expected.md` and `runs.md` document the plugin run with local synthetic files.
