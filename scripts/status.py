#!/usr/bin/env python3
"""Progress report: questions with a Decision filled, artifact sections ticked."""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
tq = ta = 0
print(f"{'Layer':32} {'Qs decided':>11} {'Sections':>9} {'Checks':>7}")
for d in sorted((root / "layers").iterdir()):
    if not d.is_dir(): continue
    q = (d / "questions.md").read_text()
    total = len(re.findall(r"^### Q\d", q, re.M))
    done = len(re.findall(r"^- \*\*Decision:\*\* \S", q, re.M))
    a = next(d.glob("artifact-*.md")).read_text()
    secs = re.findall(r"^\| \d+\.\d+ .*\| (☐|☑|✅|x|X) \|$", a, re.M)
    sdone = sum(s != "☐" for s in secs)
    checks = a.count("- [x]")
    tq += total; ta += done
    print(f"{d.name:32} {done:>4}/{total:<6} {sdone:>3}/{len(secs):<5} {checks:>3}/6")
print(f"\nTotal: {ta}/{tq} questions decided ({ta/tq*100:.0f}%)")
