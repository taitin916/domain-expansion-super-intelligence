#!/usr/bin/env python3
"""Runnable deficiency-equation example: UNSAT (unsatisfiability).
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

import random

def parse(text):
    variables = clauses_expected = None
    tokens = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "c" or line.startswith("c "):
            continue
        if line.startswith("p"):
            parts = line.split()
            if variables is not None or tokens or len(parts) != 4 \
                    or parts[0] != "p" or parts[1] != "cnf":
                raise ValueError(f"malformed header: {line!r}")
            variables = parse_int(parts[2], "variable count")
            clauses_expected = parse_int(parts[3], "clause count")
            if variables < 0 or clauses_expected < 0:
                raise ValueError("header counts must be nonnegative")
            continue
        tokens.extend(line.split())
    if variables is None:
        raise ValueError("missing 'p cnf V C' header")
    clauses, current = [], []
    for token in tokens:
        lit = parse_int(token, "literal")
        if lit == 0:
            clauses.append(current)
            current = []
        else:
            if abs(lit) > variables:
                raise ValueError(f"literal {lit} outside 1..{variables}")
            current.append(lit)
    if current:
        raise ValueError("final clause is not terminated by 0")
    if len(clauses) != clauses_expected:
        raise ValueError(f"header declares {clauses_expected} clauses, "
                         f"body holds {len(clauses)}")
    return clauses

def dpll(clauses, order_fn, budget):
    ops = [0]
    def simplify(cls, lit):
        out = []
        for c in cls:
            ops[0] += 1
            check_budget(ops[0], budget)
            if lit in c:
                continue
            out.append([l for l in c if l != -lit])
        return out
    def solve(cls, assign):
        while True:
            if not cls:
                return assign
            if any(len(c) == 0 for c in cls):
                return None
            unit = next((c[0] for c in cls if len(c) == 1), None)
            if unit is None:
                break
            assign = assign + [unit]
            cls = simplify(cls, unit)
        var = order_fn(cls)
        for lit in (var, -var):
            r = solve(simplify(cls, lit), assign + [lit])
            if r is not None:
                return r
        return None
    try:
        sol = solve([list(c) for c in clauses], [])
    except Censored:
        return None, ops[0], True
    return sol, ops[0], False

def majority(cls):
    score = {}
    for c in cls:
        for l in c:
            score[abs(l)] = score.get(abs(l), 0) + 1
    return max(score, key=score.get)

def jw(cls):
    score = {}
    for c in cls:
        for l in c:
            score[abs(l)] = score.get(abs(l), 0) + 2 ** -len(c)
    return max(score, key=score.get)

def first(cls):
    return abs(cls[0][0])

def main():
    a = main_args()
    try:
        clauses = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    rng = random.Random(20261222)
    methods = [("majority", majority), ("jeroslow-wang", jw), ("first", first),
               ("random(seed=20261222)",
                lambda cls: rng.choice(sorted({abs(l) for c in cls for l in c})))]
    raw = []
    for name, fn in methods:
        sol, ops, censored = dpll(clauses, fn, a.budget)
        if censored:
            raw.append((name, "censored", ops, None, None))
            continue
        verdict = "SAT" if sol is not None else "UNSAT"
        verified = True
        if sol is not None:
            s = set(sol)
            verified = all(any(l in s for l in c) for c in clauses)
        raw.append((name, verdict, ops, verdict, verified))
    rows, ref, shown = effort_rows(raw)
    print(f"problem: {a.problem}  clauses={len(clauses)}  verdict={shown}  "
          f"spread reference ops={ref}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
