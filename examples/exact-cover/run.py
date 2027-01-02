#!/usr/bin/env python3
"""Runnable deficiency-equation example: Exact cover.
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
    universe, sets = None, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "universe":
            if universe is not None or len(parts) != 2:
                raise ValueError(f"malformed universe line: {line!r}")
            universe = parse_int(parts[1], "universe")
            if universe < 0:
                raise ValueError("universe must be nonnegative")
        else:
            if universe is None:
                raise ValueError("sets before the universe line")
            members = [parse_int(t, "element") for t in parts]
            if any(not 0 <= x < universe for x in members):
                raise ValueError(f"element outside 0..{universe - 1}: {line!r}")
            if len(set(members)) != len(members):
                raise ValueError(f"repeated element in set: {line!r}")
            sets.append(members)
    if universe is None:
        raise ValueError("missing universe line")
    return universe, sets

def solve(universe, sets, choose, budget):
    ops = [0]
    def rec(uncovered, chosen):
        if not uncovered:
            return chosen
        x, cost = choose(uncovered, sets)
        ops[0] += cost
        check_budget(ops[0], budget)
        for i, s in enumerate(sets):
            ops[0] += 1
            check_budget(ops[0], budget)
            if x in s and set(s) <= uncovered:
                r = rec(uncovered - set(s), chosen + [i])
                if r is not None:
                    return r
        return None
    try:
        sol = rec(set(range(universe)), [])
    except Censored:
        return None, ops[0], True
    return sol, ops[0], False

def mrv(uncovered, sets):
    return min(uncovered, key=lambda x: sum(1 for s in sets if x in s)), len(sets)

def first(uncovered, sets):
    return min(uncovered), 1

def max_degree(uncovered, sets):
    return max(uncovered, key=lambda x: sum(1 for s in sets if x in s)), len(sets)

def main():
    a = main_args()
    try:
        universe, sets = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    raw = []
    for name, fn in [("mrv", mrv), ("first", first),
                     ("max-degree", max_degree)]:
        sol, ops, censored = solve(universe, sets, fn, a.budget)
        if censored:
            raw.append((name, "censored", ops, None, None))
            continue
        verdict = f"cover={sol is not None}"
        verified = True
        if sol is not None:
            covered = [x for i in sol for x in sets[i]]
            verified = sorted(covered) == list(range(universe))
        raw.append((name, verdict, ops, verdict, verified))
    rows, ref, shown = effort_rows(raw)
    print(f"problem: {a.problem}  universe={universe}  sets={len(sets)}  "
          f"verdict={shown}  spread reference ops={ref}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
