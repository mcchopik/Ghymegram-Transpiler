import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from swift_to_kotlin import compile_sources


def collect(root):
    files = []
    for current, dirs, names in os.walk(root):
        if ".git" in dirs:
            dirs.remove(".git")
        for name in names:
            if name.endswith(".swift"):
                files.append(os.path.join(current, name))
    files.sort()
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--package", default="ios.generated")
    args = parser.parse_args()

    files = collect(args.src)
    if args.limit:
        files = files[:args.limit]

    ok = 0
    failures = []
    for path in files:
        relative = os.path.relpath(path, args.src)
        try:
            with open(path, encoding="utf-8", errors="ignore") as handle:
                source = handle.read()
            kotlin = compile_sources([source], args.package)
            target = os.path.join(args.out, relative[:-5] + ".kt")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(kotlin)
            ok += 1
        except Exception as error:
            failures.append({"file": relative, "error": str(error)})

    os.makedirs(args.out, exist_ok=True)
    report = {
        "total": len(files),
        "ok": ok,
        "failed": len(failures),
        "failures": failures[:500],
    }
    with open(os.path.join(args.out, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)

    print("total=%d ok=%d failed=%d" % (len(files), ok, len(failures)))


if __name__ == "__main__":
    main()
