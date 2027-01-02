#!/usr/bin/env python3
"""Runnable deficiency-equation example: Sudoku.
Usage: python3 run.py [problem.txt] [--delta-max 0.0001] [--budget OPS]
Equation: G=(mu,gamma,A,delta_max,pi); an inclination succeeds on this one
instance when delta <= delta_max. Delta here is effort deficiency max(0, 1 - reference_ops/ops) against a spread reference: the fewest operations among the tested inclinations, not the strongest known method. A wrong or unverified verdict is delta = 1.
A method stopped by --budget is censored: neither success nor failure,
counted in the censored fraction beside delta. Malformed input is
rejected, never solved as a different problem.
"""

import argparse, re, sys

class Censored(Exception):
    pass

INT = re.compile(r"-?(0|[1-9][0-9]*)\Z")

def main_args():
    p = argparse.ArgumentParser()
    p.add_argument("problem", nargs="?", default="problem.txt")
    p.add_argument("--delta-max", type=float, default=0.0001,
                   help="allowed deficiency, default 0.0001 = 0.01%%")
    p.add_argument("--budget", type=int, default=None,
                   help="effort budget in counted operations; a method that "
                        "exceeds it is censored, not failed")
    a = p.parse_args()
    if not 0 <= a.delta_max <= 1:
        p.error('--delta-max must be a fraction in [0, 1] (0.0001 = 0.01%, 0.01 = 1%, 0.67 = 67%)')
    if a.budget is not None and a.budget < 0:
        p.error('--budget must be nonnegative')
    return a

def check_budget(ops, budget):
    if budget is not None and ops > budget:
        raise Censored

def report(rows, delta_max):
    print(f"{'inclination':<28} {'result':<22} {'ops':>10} {'delta %':>10} {'eta %':>9}  verdict")
    for name, result, ops, delta in rows:
        if delta is None:
            print(f"{name:<28} {str(result):<22} {ops:>10} {'-':>10} {'-':>9}  CENSORED")
        else:
            verdict = "SUCCESS" if delta <= delta_max else "FAILURE"
            print(f"{name:<28} {str(result):<22} {ops:>10} {delta*100:>10.4f} {(1-delta)*100:>9.4f}  {verdict}")
    ok = sum(1 for r in rows if r[3] is not None and r[3] <= delta_max)
    bad = sum(1 for r in rows if r[3] is not None and r[3] > delta_max)
    censored = sum(1 for r in rows if r[3] is None)
    print(f"instances: 1  inclinations: {len(rows)}  success: {ok}  failure: {bad}  "
          f"censored: {censored}  censored_fraction: {censored/len(rows):.4f}  "
          f"delta_max: {delta_max*100:g}%")
    print("one instance: inclinations are methods compared, not a case rate")

def parse_int(token, what):
    if not INT.match(token):
        raise ValueError(f"{what} is not a plain integer: {token!r}")
    return int(token)

def effort_rows(raw):
    """Decision rows: delta against the spread reference (best tested).

    raw entries are (name, result, ops, verdict, verified); verdict None
    means censored. Disagreement or a failed witness check is delta = 1.
    """
    verdicts = {r[3] for r in raw if r[3] is not None}
    agree = len(verdicts) <= 1
    completed = [r for r in raw if r[3] is not None and r[4] and agree]
    ref = min((r[2] for r in completed), default=None)
    rows = []
    for name, result, ops, verdict, verified in raw:
        if verdict is None:
            rows.append((name, result, ops, None))
        elif not verified or not agree:
            rows.append((name, result, ops, 1.0))
        elif ops == 0 or ref == 0:
            rows.append((name, result, ops, 0.0))
        else:
            rows.append((name, result, ops, max(0.0, 1 - ref / ops)))
    shown = verdicts.pop() if len(verdicts) == 1 else "unmeasured"
    return rows, ref, shown

def parse(text):
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cells = [ch for ch in line if not ch.isspace()]
        if len(cells) != 9 or any(ch not in "123456789." for ch in cells):
            raise ValueError(f"malformed Sudoku row: {line!r}")
        rows.append([int(ch) if ch.isdigit() else 0 for ch in cells])
    if len(rows) != 9:
        raise ValueError(f"expected 9 rows, found {len(rows)}")
    return rows

def units(grid):
    for r in range(9):
        yield [grid[r][c] for c in range(9)]
    for c in range(9):
        yield [grid[r][c] for r in range(9)]
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            yield [grid[r][c] for r in range(br, br + 3)
                   for c in range(bc, bc + 3)]

def givens_consistent(grid):
    for unit in units(grid):
        givens = [x for x in unit if x]
        if len(set(givens)) != len(givens):
            return False
    return True

def candidates(grid, r, c):
    used = set(grid[r]) | {grid[i][c] for i in range(9)} | \
           {grid[i][j] for i in range(r // 3 * 3, r // 3 * 3 + 3)
            for j in range(c // 3 * 3, c // 3 * 3 + 3)}
    return [d for d in range(1, 10) if d not in used]

def solve(grid, choose, budget):
    grid = [row[:] for row in grid]
    if not givens_consistent(grid):
        return False, grid, 1, False
    ops = [0]
    def rec():
        empties = [(r, c) for r in range(9) for c in range(9)
                   if grid[r][c] == 0]
        if not empties:
            return True
        r, c = choose(grid, empties)
        ops[0] += len(empties)
        check_budget(ops[0], budget)
        for d in candidates(grid, r, c):
            grid[r][c] = d
            if rec():
                return True
            grid[r][c] = 0
        return False
    try:
        ok = rec()
    except Censored:
        return None, grid, ops[0], True
    return ok, grid, ops[0], False

def mrv(grid, empties):
    return min(empties, key=lambda rc: len(candidates(grid, *rc)))

def first(grid, empties):
    return empties[0]

def main():
    a = main_args()
    try:
        grid = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    raw = []
    for name, fn in [("mrv", mrv), ("first-cell", first)]:
        ok, solved, ops, censored = solve(grid, fn, a.budget)
        if censored:
            raw.append((name, "censored", ops, None, None))
            continue
        verdict = f"solved={ok}"
        verified = True
        if ok:
            verified = (
                all(sorted(unit) == list(range(1, 10)) for unit in units(solved))
                and all(grid[r][c] in (0, solved[r][c])
                        for r in range(9) for c in range(9)))
        raw.append((name, verdict, ops, verdict, verified))
    rows, ref, shown = effort_rows(raw)
    givens = sum(1 for row in grid for x in row if x)
    print(f"problem: {a.problem}  givens={givens}  verdict={shown}  "
          f"spread reference ops={ref}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
