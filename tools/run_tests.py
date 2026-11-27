import difflib
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
COMPILER = ROOT / "tools" / "swift_to_kotlin.py"
CASES_DIR = ROOT / "tests" / "cases"
EXPECTED_DIR = ROOT / "tests" / "expected"


def run_case(case, expected_path, workdir):
    target = workdir / (case.stem + ".kt")
    result = subprocess.run(
        [sys.executable, str(COMPILER), "--input", str(case), "--out", str(target)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False, result.stderr.strip()
    if not expected_path.exists():
        return False, "missing expected file: %s" % expected_path
    actual = target.read_text(encoding="utf-8")
    expected = expected_path.read_text(encoding="utf-8")
    if actual == expected:
        return True, ""
    diff = difflib.unified_diff(
        expected.splitlines(keepends=True),
        actual.splitlines(keepends=True),
        fromfile="expected",
        tofile="actual",
    )
    return False, "".join(diff).rstrip()


def main():
    cases = sorted(CASES_DIR.glob("*.swift"))
    passed = 0
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        for case in cases:
            expected_path = EXPECTED_DIR / (case.stem + ".kt")
            ok, detail = run_case(case, expected_path, workdir)
            if ok:
                passed += 1
                print("PASS %s" % case.stem)
            else:
                failed += 1
                print("FAIL %s" % case.stem)
                if detail:
                    print(detail)
    print("total=%d passed=%d failed=%d" % (len(cases), passed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
