#!/usr/bin/env python3
"""Runnable deficiency-equation example: Subset-sum.
Usage: python3 run.py [problem.txt] [--delta-max 0.0001] [--budget OPS]
Equation: G=(mu,gamma,A,delta_max,pi); an inclination succeeds on this one
instance when delta <= delta_max. Delta here is value deficiency (best_possible - found)/target against the exact best possible sum.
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
    target, nums = None, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "target":
            if target is not None or len(parts) != 2:
                raise ValueError(f"malformed target line: {line!r}")
            target = parse_int(parts[1], "target")
            if target < 0:
                raise ValueError("target must be nonnegative")
        else:
            if target is None:
                raise ValueError("numbers before the target line")
            for token in parts:
                n = parse_int(token, "number")
                if n <= 0:
                    raise ValueError("numbers must be positive")
                nums.append(n)
    if target is None:
        raise ValueError("missing target line")
    return target, nums

def greedy(target, nums, reverse, budget):
    s = ops = 0
    chosen = []
    try:
        for i in sorted(range(len(nums)), key=lambda i: nums[i],
                        reverse=reverse):
            ops += 1
            check_budget(ops, budget)
            if s + nums[i] <= target:
                s += nums[i]
                chosen.append(i)
    except Censored:
        return None, ops, True
    verified = sum(nums[i] for i in chosen) == s <= target
    return (s, verified), ops, False

def exact(target, nums, budget):
    reach = {0}
    ops = 0
    try:
        for x in nums:
            reach |= {s + x for s in list(reach) if s + x <= target}
            ops += len(reach)
            check_budget(ops, budget)
    except Censored:
        return None, ops, True
    return max(reach), ops, False

def main():
    a = main_args()
    try:
        target, nums = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    best, eops, exact_censored = exact(target, nums, a.budget)
    rows = []
    for name, rev in [("descending-greedy", True), ("ascending-greedy", False)]:
        got, ops, censored = greedy(target, nums, rev, a.budget)
        if censored:
            rows.append((name, "censored", ops, None))
            continue
        s, verified = got
        if not verified:
            rows.append((name, f"sum={s}", ops, 1.0))
        elif exact_censored or target == 0:
            delta = None if exact_censored else 0.0
            rows.append((name, f"sum={s}", ops, delta))
        else:
            rows.append((name, f"sum={s}", ops, (best - s) / target))
    if exact_censored:
        rows.append(("exact-dp(reference)", "censored", eops, None))
    else:
        rows.append(("exact-dp(reference)", f"sum={best}", eops, 0.0))
    print(f"problem: {a.problem}  numbers={len(nums)}  target={target}  "
          f"best possible={'unmeasured' if exact_censored else best}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
