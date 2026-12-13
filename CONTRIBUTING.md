# Contributing to Mechanism Studio

Start with [setup](README.md#set-up-a-checkout), [architecture](ARCHITECTURE.md) and [the production skill](.agents/skills/produce-explainer/SKILL.md). Use Python 3.12 and FFmpeg. Run `python bootstrap.py --no-weights` for tests and silent proofs, or `python bootstrap.py` for narration. Companion skills are optional. Keep all reasoning in the active conversation. Do not add provider clients, execution of project code or credential requirements.

## Keep changes focused

1. State the teaching goal, the visible change and an invariant that must survive it. Identify a failure case and the smallest example that reproduces it. Keep a copy of the original result.
2. Prefer a drawing, symbol or bounded event. For new behaviors extend the schema, renderer, cache dependencies and checks together. Add a small, original, redistributable example. Preserve previous story versions and stable beat IDs.
3. Use a focused test that fails for the old behavior. Include an unrelated topic or a changed input, invalid data and a seek across a cut. Test before and after a landing, including a failed or repeated action. Keep network access out of tests.
4. Run a fresh strict render for a visual change. Inspect the actual MP4 with sound, a phone-size view, an intermediate frame and the last hold. Check the worked example independently. Allow two focused editorial passes by default, then record remaining gaps. Document any deviations and avoid repeating unrelated checks.

## Local checks

```powershell
$python = ".venv/Scripts/python.exe"
$env:STUDIO_SKILLS = "builtin"
& $python -m studio doctor --core
& $python -m pytest -q
ruff check bootstrap.py studio tests tools
ruff format --check bootstrap.py studio tests tools
```

Ruff is an optional contributor tool. The repository uses its standard formatting. For rendering changes, copy an example to a fresh directory in productions, then run validate, render with --strict, inspect and review there. Follow the [performance protocol](benchmarks/efficiency/README.md) for efficiency claims. Use the [production comparison](benchmarks/production/README.md) for visual and reliability claims.

## Pull request checklist

Use a topic branch from main. On Linux use `.venv/bin/python` and `export STUDIO_SKILLS=builtin`. [CI](.github/workflows/ci.yml) runs lint, offline render tests, a pinned dependency audit and Gitleaks. Reproduce the security checks with `pip-audit --strict --no-deps --disable-pip -r requirements.lock` and `gitleaks git --redact --log-opts="--all" .`. Inspect `git diff --cached` before committing. Follow [SECURITY.md](SECURITY.md) for private reports.

- Explain what viewers can now infer and what still needs inspection. Include affected modules, tests, a short before/after comparison and a reproduction command.
- Record the source, permitted use and provenance of new assets. Keep private reference movies, raw documents, weights, project exports and caches out of commits. Use shareable synthetic fixtures.
- Include measured output settings, quality warnings and a digest for important proof cuts. Distinguish self-review from independent validation. Report any skipped checks.
- Update AGENTS.md, the project skill and interface documentation when the authoring contract changes. Avoid changing shared user skills or unrelated files.
