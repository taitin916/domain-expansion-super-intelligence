#!/usr/bin/env python3
"""Runnable deficiency-equation example: Knapsack.
Usage: python3 run.py [problem.txt] [--delta-max 0.0001] [--budget OPS]
Equation: G=(mu,gamma,A,delta_max,pi); an inclination succeeds on this one
instance when delta <= delta_max. Delta here is value deficiency (optimum - value)/optimum against the exact optimum computed by the reference solver.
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
    cap, items = None, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "capacity":
            if cap is not None or len(parts) != 2:
                raise ValueError(f"malformed capacity line: {line!r}")
            cap = parse_int(parts[1], "capacity")
            if cap < 0:
                raise ValueError("capacity must be nonnegative")
        else:
            if cap is None or len(parts) != 2:
                raise ValueError(f"malformed item line: {line!r}")
            w = parse_int(parts[0], "weight")
            v = parse_int(parts[1], "value")
            if w <= 0 or v < 0:
                raise ValueError("item weight must be positive, value nonnegative")
            items.append((w, v))
    if cap is None:
        raise ValueError("missing capacity line")
    return cap, items

def greedy(cap, items, key, budget):
    order = sorted(range(len(items)), key=lambda i: -key(items[i]))
    w = v = ops = 0
    chosen = []
    try:
        for i in order:
            ops += 1
            check_budget(ops, budget)
            if w + items[i][0] <= cap:
                w += items[i][0]
                v += items[i][1]
                chosen.append(i)
    except Censored:
        return None, ops, True
    verified = (sum(items[i][0] for i in chosen) <= cap
                and sum(items[i][1] for i in chosen) == v)
    return (v, verified), ops, False

def exact(cap, items, budget):
    dp = [0] * (cap + 1)
    ops = 0
    try:
        for w, v in items:
            for c in range(cap, w - 1, -1):
                ops += 1
                check_budget(ops, budget)
                dp[c] = max(dp[c], dp[c - w] + v)
    except Censored:
        return None, ops, True
    return dp[cap], ops, False

def main():
    a = main_args()
    try:
        cap, items = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    opt, eops, exact_censored = exact(cap, items, a.budget)
    methods = [("density-greedy", lambda it: it[1] / it[0]),
               ("value-greedy", lambda it: it[1]),
               ("weight-greedy", lambda it: -it[0])]
    rows = []
    for name, key in methods:
        got, ops, censored = greedy(cap, items, key, a.budget)
        if censored:
            rows.append((name, "censored", ops, None))
            continue
        v, verified = got
        if not verified:
            rows.append((name, f"value={v}", ops, 1.0))
        elif exact_censored:
            # The result stands, but its deficiency is unmeasured.
            rows.append((name, f"value={v}", ops, None))
        elif opt == 0:
            rows.append((name, f"value={v}", ops, 0.0 if v == 0 else 1.0))
        else:
            rows.append((name, f"value={v}", ops, (opt - v) / opt))
    if exact_censored:
        rows.append(("exact-dp(reference)", "censored", eops, None))
    else:
        rows.append(("exact-dp(reference)", f"value={opt}", eops, 0.0))
    print(f"problem: {a.problem}  items={len(items)}  capacity={cap}  "
          f"optimum={'unmeasured' if exact_censored else opt}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
