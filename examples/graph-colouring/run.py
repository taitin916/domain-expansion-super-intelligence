#!/usr/bin/env python3
"""Runnable deficiency-equation example: Graph colouring.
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
    k, edges = None, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "colours":
            if k is not None or len(parts) != 2:
                raise ValueError(f"malformed colours line: {line!r}")
            k = parse_int(parts[1], "colours")
            if k < 1:
                raise ValueError("colours must be at least 1")
        else:
            if k is None or len(parts) != 2:
                raise ValueError(f"malformed edge line: {line!r}")
            u = parse_int(parts[0], "vertex")
            v = parse_int(parts[1], "vertex")
            if u < 0 or v < 0:
                raise ValueError("vertices must be nonnegative")
            edges.append((u, v))
    if k is None:
        raise ValueError("missing colours line")
    if not edges:
        raise ValueError("at least one edge is required")
    n = 1 + max(max(e) for e in edges)
    adj = {i: set() for i in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return k, adj

def solve(k, adj, choose, budget):
    if any(v in adj[v] for v in adj):
        return False, {}, 1, False
    colour, ops = {}, [0]
    def rec():
        if len(colour) == len(adj):
            return True
        v = choose(adj, colour)
        ops[0] += len(adj)
        check_budget(ops[0], budget)
        used = {colour[u] for u in adj[v] if u in colour}
        for c in range(k):
            if c in used:
                continue
            colour[v] = c
            if rec():
                return True
            del colour[v]
        return False
    try:
        ok = rec()
    except Censored:
        return None, {}, ops[0], True
    return ok, dict(colour), ops[0], False

def dsatur(adj, colour):
    return max((v for v in adj if v not in colour),
               key=lambda v: (len({colour[u] for u in adj[v] if u in colour}),
                              len(adj[v])))

def input_order(adj, colour):
    return min(v for v in adj if v not in colour)

def degree(adj, colour):
    return max((v for v in adj if v not in colour),
               key=lambda v: len(adj[v]))

def main():
    a = main_args()
    try:
        k, adj = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    rng = random.Random(20261222)
    methods = [("dsatur", dsatur), ("degree", degree),
               ("input-order", input_order),
               ("random(seed=20261222)",
                lambda adj, c: rng.choice([v for v in adj if v not in c]))]
    raw = []
    for name, fn in methods:
        ok, colour, ops, censored = solve(k, adj, fn, a.budget)
        if censored:
            raw.append((name, "censored", ops, None, None))
            continue
        verdict = f"{k}-colourable={ok}"
        verified = True
        if ok:
            verified = (len(colour) == len(adj)
                        and all(0 <= colour[v] < k for v in adj)
                        and all(colour[u] != colour[v]
                                for u in adj for v in adj[u]))
        raw.append((name, verdict, ops, verdict, verified))
    rows, ref, shown = effort_rows(raw)
    print(f"problem: {a.problem}  vertices={len(adj)}  colours={k}  "
          f"verdict={shown}  spread reference ops={ref}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
