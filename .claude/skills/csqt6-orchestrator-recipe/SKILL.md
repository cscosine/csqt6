---
name: csqt6-orchestrator-recipe
description: >-
  Changes and checks the csqt6 build recipe, on csorchestrator 1.0. Use when updating the version of Qt, its modules,
  configure options, system packages or platforms, regenerating the GitHub workflow, or reading a failure of its CI.
---

# The csqt6 recipe

Everything is in [`csqt6_project.py`](../../../csqt6_project.py), csorchestrator's project API with a build of its own
commands (`toolbox.commands`): `init-repository`, `configure`, `cmake --build`, `cmake --install`.

## Never build Qt locally

`csorchestrator run` compiles Qt: hours, tens of GB. Check a change with the tests, `describe` and the generated
workflow; GitHub builds it (`gh workflow run csqt6.yml --ref <branch>`).

## After a change

```bash
pytest
csorchestrator --recipe csqt6_project.py generate github   # then read the diff of .github/workflows/csqt6.yml
pre-commit run --all-files
```

## What to look at

- **A new Qt**: `QT`, and `VERSION` back to `<Qt>-cs.1` (never `-rc`: the tag says it); `version` of `pyproject.toml` is Qt's. Its new modules: one
  licensed under the GPL only goes in `EXCLUDED_MODULES`. The minimum macOS (`CONFIGURE_ON`). The README's "Rebuilding
  Qt" has the same commands: keep it aligned.
- **The same Qt, built otherwise**: the next `-cs.N`.
- **System packages**: `BUILD_PACKAGES` are the build's; `RUNTIME_PACKAGES` and `RUNTIME_PACKAGES_OF` go to the consumers, and
  `check_packages.py` fails the Linux builds when Qt's programs, its base libraries or the xcb plugin need one more: add
  the ones it names. The packages
  of any other plugin are said by the application that ships it.
- **A platform**: `variants()`; the tests check that every default variant of a consumer finds a Qt.
