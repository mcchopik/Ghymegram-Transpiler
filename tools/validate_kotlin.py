import argparse
import json
import os

from tree_sitter_language_pack import get_parser


def declarations(source, parser):
    tree = parser.parse(source)
    if tree.root_node.has_error:
        return None
    names = []
    for node in tree.root_node.children:
        if node.type in ("property_declaration", "function_declaration"):
            for child in node.children:
                if child.type == "simple_identifier":
                    names.append(source[child.start_byte:child.end_byte].decode("utf-8", "ignore"))
                    break
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    parser = get_parser("kotlin")
    valid = []
    seen = set()
    total = 0
    for root, dirs, files in os.walk(args.src):
        for name in files:
            if not name.endswith(".kt"):
                continue
            total += 1
            path = os.path.join(root, name)
            with open(path, "rb") as handle:
                source = handle.read()
            names = declarations(source, parser)
            if names is None:
                continue
            if any(n in seen for n in names):
                continue
            seen.update(names)
            valid.append(os.path.relpath(path, args.src))

    parent = os.path.dirname(args.out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump({"total": total, "valid": len(valid), "files": valid}, handle, indent=2)
    print("total=%d valid=%d" % (total, len(valid)))


if __name__ == "__main__":
    main()
