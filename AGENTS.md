# PythonFerrofluidTerminal Repository Instructions

## Scope

PythonFerrofluidTerminal is one Python 3 standard-library script. It draws a ferrofluid dish with 24-bit upper half blocks. `checks/js-twin.mjs` compares the animation update with the source page.

## Behavior contracts

- The `PAGE` section ports the source page's animation frame update and ferrofluid height equations. Keep constants, operation order and names in sync with `../../ThreeJS/ThreeJSFerrofluid/index.html`.
- Never change the source page to make this twin pass.
- Python standard library only. Do not add packages, build tools, workflows or caches.
- Use upper-half block `▀` cells with separate top and bottom RGB colours. Keep snapshot output plain text.
- `Q`, `Esc`, Ctrl+C and exceptions restore terminal state. Ignore complete and split special-key sequences.
- Keys: arrows move magnet; Space toggles press; `+`/`-` adjust strength; `H`/`J` adjust spike height; `S`/`A` adjust spacing; `R`/`F` adjust roughness; `M` toggles magnet visibility.

## Verification

```sh
python3 -B ferrofluid.py --selftest
python3 -B ferrofluid.py --selftest-control
node checks/js-twin.mjs
node checks/js-twin.mjs --control
COLUMNS=120 LINES=40 python3 -B ferrofluid.py --at 3
COLUMNS=30 LINES=10 python3 -B ferrofluid.py --at 1
COLUMNS=120 LINES=40 python3 -B ferrofluid.py --bench 90
```

## Repository safety

- Use `SUDARSHANCHAUDHARI <sunny.sudarshan@gmail.com>` for Git operations.
- Stage files explicitly; do not use `git add .`.
- Never commit `.env*`, credentials, private keys, host-local state, or generated caches.
- Visibility is not decided yet. Treat everything committed here as if it will be world-readable.
- Do not add GitHub Actions workflows.
