# Ghymegram Transpiler

Public playground for translating Telegram-iOS Swift sources into Kotlin for the Ghymegram Android client.

## What is here

- `tools/swift_to_kotlin.py` — hand-written Python tokenizer/parser/emitter for a Swift subset (constants, functions, enums, arithmetic, switch).
- `tools/ios_metrics_bridge.py` — earlier regex-based bridge that extracts `CGFloat` constants only.
- `tools/transpile_all.py` — batch driver: walks a Swift source tree, transpiles every `.swift`, writes Kotlin next to it under `--out`, and emits `report.json` with per-file failures.
- `tools/shiftjs/` — second backend: wrapper around the third-party `shift.js` Swift-to-JavaScript transpiler (Node.js/npm required). See `tools/shiftjs/README.md`.

## Run locally

```bash
python3 tools/transpile_all.py --src /path/to/Telegram-iOS --out out
cat out/report.json
```

## JavaScript backend

The Python backend above emits Kotlin and needs no external packages. The alternative Node-based backend emits JavaScript with `shift.js`, which the wrapper installs locally on first use:

```bash
bash tools/shiftjs/wrapper.sh --out out/js /path/to/Telegram-iOS/SomeFile.swift
```

`--out` is required and inputs may be `.swift` files or directories. It covers only a small Swift subset and cannot translate UIKit/AsyncDisplayKit code, so keep using the Python backend for Kotlin output.

## Run on GitHub

`workflow_dispatch` the `transpile.yml` workflow. It clones Telegram-iOS at a pinned commit, runs the batch driver with Python (no external packages required for the hand-written compiler), and uploads the generated Kotlin plus the failure report as an artifact. A second job installs `tree-sitter-swift` and prints the Swift CST for the two metric files, so the regex compiler and a real parser can be compared.

## Scope

Swift source-to-source is only feasible for pure logic: `let`/`var`, functions, enums, arithmetic, switches. UIKit / AsyncDisplayKit code cannot be translated to Android views; those screens are ported by hand in the Ghymegram Android repository.
