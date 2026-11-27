# shift.js backend

Swift to JavaScript transpilation with the third-party [`shift.js`](https://www.npmjs.com/package/shift.js) compiler from [`shift-js/shift-js`](https://github.com/shift-js/shift-js), used as a second backend alongside the hand-written Python Swift-to-Kotlin compiler.

## What it does

`shift.js` lexes and parses Swift source and emits JavaScript (via Escodegen). It covers a subset of the language: scalar and collection types, arithmetic and logical operators, control flow, and functions. This wrapper installs the npm package locally, stages the requested Swift files in a temporary directory (the upstream CLI writes `.js` files next to its inputs), and copies the generated JavaScript into the output directory.

## Install

Node.js 4 or newer and npm are required. The wrapper installs the package on first use:

```bash
npm install --prefix tools/shiftjs shift.js
```

## Usage

```bash
bash tools/shiftjs/wrapper.sh --out out/js path/to/File.swift
bash tools/shiftjs/wrapper.sh --out out/js path/to/FileA.swift path/to/FileB.swift
bash tools/shiftjs/wrapper.sh --out out/js SwiftSources/
```

`--out` (or `-o`) chooses the JavaScript output directory. Each remaining argument is a `.swift` file or a directory searched recursively for `.swift` files. File paths with spaces are supported.

## Limitations

- Only a subset of Swift: no classes, structs, enums, protocols, extensions, generics, optionals, or error handling; no UIKit, Foundation, AsyncDisplayKit, or Swift concurrency. UI-heavy Telegram-iOS sources cannot be translated.
- Value types such as arrays and dictionaries are emitted with JavaScript reference semantics, so generated code can behave differently from real Swift.
- Version 0.1.1 is effectively unmaintained; treat output as experimental and review it before use.
- The wrapper stages inputs in a temporary directory, so relative import-like references inside the Swift sources are not resolved.

## License

`shift.js` is MIT licensed; see the [upstream license](https://github.com/shift-js/shift-js/blob/develop/docs/LICENSE). This wrapper is part of the Ghymegram Transpiler playground.

## Source

- Project: https://github.com/shift-js/shift-js
- npm package: https://www.npmjs.com/package/shift.js
