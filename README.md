# Ghymegram Transpiler

Public playground for translating Telegram-iOS Swift sources into Kotlin for the Ghymegram Android client.

## What is here

- `tools/swift_to_kotlin.py` — hand-written Python tokenizer/parser/emitter for a Swift subset (constants, functions, enums, arithmetic, switch).
- `tools/ios_metrics_bridge.py` — earlier regex-based bridge that extracts `CGFloat` constants only.
- `tools/transpile_all.py` — batch driver: walks a Swift source tree, transpiles every `.swift`, writes Kotlin next to it under `--out`, and emits `report.json` with per-file failures.

## Run locally

```bash
python3 tools/transpile_all.py --src /path/to/Telegram-iOS --out out
cat out/report.json
```

## Run on GitHub

`workflow_dispatch` the `transpile.yml` workflow. It clones Telegram-iOS at a pinned commit, runs the batch driver with Python (no external packages required for the hand-written compiler), and uploads the generated Kotlin plus the failure report as an artifact. A second job installs `tree-sitter-swift` and prints the Swift CST for the two metric files, so the regex compiler and a real parser can be compared.

## Scope

Swift source-to-source is only feasible for pure logic: `let`/`var`, functions, enums, arithmetic, switches. UIKit / AsyncDisplayKit code cannot be translated to Android views; those screens are ported by hand in the Ghymegram Android repository.
