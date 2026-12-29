"""Tiny test-program tool: validate a limits file, then run a lot against it.."""
import argparse, csv, json, math, sys
from pathlib import Path

def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def validate(limits):
    """Return a list of problems. An empty list means the program may ship."""
    if not limits:
        return ["no tests in the limits file"]
    problems, seen = [], set()
    for row in limits:
        num = row["test_num"]
        if num in seen:
            problems.append(f"test {num}: duplicate test number")
        seen.add(num)
        try:
            lower, upper = float(row["lower"]), float(row["upper"])
            if not (math.isfinite(lower) and math.isfinite(upper)):
                raise ValueError
            if lower >= upper:
                problems.append(f"test {num}: lower limit is not below upper limit")
        except ValueError:
            problems.append(f"test {num}: limit is not a number")
        if row["hard_bin"] == "1":
            problems.append(f"test {num}: bin 1 is reserved for good parts")
    return problems

def run(limits, parts):
    """First failing test decides the bin, like stop-on-fail in production."""
    bins = {}
    for part in parts:
        result = "1"
        for t in limits:
            value = float(part[t["test_num"]])
            if not float(t["lower"]) <= value <= float(t["upper"]):
                result = t["hard_bin"]
                break
        bins[result] = bins.get(result, 0) + 1
    total = len(parts)
    return {"total": total, "bins": bins,
            "yield_pct": round(100 * bins.get("1", 0) / total, 2) if total else 0.0}

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["validate", "run"])
    p.add_argument("--limits", default="program/limits.csv")
    p.add_argument("--data", default="data/lot_a.csv")
    p.add_argument("--out", default="out/summary.json")
    a = p.parse_args(argv)
    limits = load(a.limits)
    problems = validate(limits)
    for line in problems:
        print("ERROR", line, file=sys.stderr)
    if problems:
        return 1                      # non-zero exit code = red pipeline
    if a.command == "run":
        summary = run(limits, load(a.data))
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(summary, indent=2))
        print(json.dumps(summary))
    return 0

if __name__ == "__main__":
    sys.exit(main())
