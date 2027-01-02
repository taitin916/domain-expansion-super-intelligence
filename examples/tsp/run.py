#!/usr/bin/env python3
"""Runnable deficiency-equation example: TSP (travelling salesman).
Usage: python3 run.py [problem.txt] [--delta-max 0.0001] [--budget OPS]
Equation: G=(mu,gamma,A,delta_max,pi); an inclination succeeds on this one
instance when delta <= delta_max. Delta here is value deficiency (tour - optimum)/optimum against the exact optimum tour.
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

import itertools, math

def parse(text):
    pts = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(f"malformed city line: {line!r}")
        try:
            x, y = float(parts[0]), float(parts[1])
        except ValueError:
            raise ValueError(f"city coordinates are not numbers: {line!r}")
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError("city coordinates must be finite")
        pts.append((x, y))
    if not pts:
        raise ValueError("at least one city is required")
    return pts

def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])

def length(pts, tour):
    return sum(dist(pts[tour[i]], pts[tour[(i + 1) % len(tour)]])
               for i in range(len(tour)))

def verified_tour(pts, tour):
    return sorted(tour) == list(range(len(pts)))

def nearest(pts, budget):
    tour, left, ops = [0], set(range(1, len(pts))), 0
    try:
        while left:
            nxt = min(left, key=lambda j: dist(pts[tour[-1]], pts[j]))
            ops += len(left)
            check_budget(ops, budget)
            tour.append(nxt)
            left.remove(nxt)
    except Censored:
        return None, ops, True
    return tour, ops, False

def savings(pts, budget):
    n = len(pts)
    routes = [[i] for i in range(n)]
    ops = 0
    pairs = sorted(((dist(pts[0], pts[i]) + dist(pts[0], pts[j])
                     - dist(pts[i], pts[j]), i, j)
                    for i in range(1, n) for j in range(i + 1, n)),
                   reverse=True)
    def route_of(x):
        return next(r for r in routes if x in r)
    try:
        for _, i, j in pairs:
            ops += 1
            check_budget(ops, budget)
            ri, rj = route_of(i), route_of(j)
            if ri is rj:
                continue
            if ri[-1] == i and rj[0] == j:
                ri += rj; routes.remove(rj)
            elif rj[-1] == j and ri[0] == i:
                rj += ri; routes.remove(ri)
            elif ri[0] == i and rj[0] == j:
                ri.reverse(); ri += rj; routes.remove(rj)
            elif ri[-1] == i and rj[-1] == j:
                rj.reverse(); ri += rj; routes.remove(rj)
    except Censored:
        return None, ops, True
    tour = [0] + [x for r in routes if 0 not in r for x in r]
    return tour, ops, False

def two_opt(pts, tour, budget):
    tour, ops, improved = tour[:], 0, True
    try:
        while improved:
            improved = False
            for i in range(len(tour) - 1):
                for j in range(i + 2, len(tour)):
                    ops += 1
                    check_budget(ops, budget)
                    cand = tour[:i + 1] + tour[i + 1:j + 1][::-1] + tour[j + 1:]
                    if length(pts, cand) < length(pts, tour) - 1e-9:
                        tour, improved = cand, True
    except Censored:
        return None, ops, True
    return tour, ops, False

def or_opt(pts, tour, budget):
    tour, ops, improved = tour[:], 0, True
    try:
        while improved:
            improved = False
            for seg in (1, 2, 3):
                for i in range(len(tour)):
                    part = [tour[(i + k) % len(tour)] for k in range(seg)]
                    rest = [x for x in tour if x not in part]
                    for j in range(len(rest) + 1):
                        ops += 1
                        check_budget(ops, budget)
                        cand = rest[:j] + part + rest[j:]
                        if length(pts, cand) < length(pts, tour) - 1e-9:
                            tour, improved = cand, True
                            break
                    if improved:
                        break
                if improved:
                    break
    except Censored:
        return None, ops, True
    return tour, ops, False

def exact(pts, budget):
    n = len(pts)
    best, ops = None, 0
    try:
        for perm in itertools.permutations(range(1, n)):
            ops += 1
            check_budget(ops, budget)
            tour_length = length(pts, [0] + list(perm))
            if best is None or tour_length < best:
                best = tour_length
    except Censored:
        return None, ops, True
    return best, ops, False

def main():
    a = main_args()
    try:
        pts = parse(open(a.problem).read())
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    opt, eops, exact_censored = exact(pts, a.budget)
    stages = []
    tour, ops, censored = nearest(pts, a.budget)
    stages.append(("nearest", tour, ops, censored))
    tour, ops, censored = savings(pts, a.budget)
    stages.append(("savings", tour, ops, censored))
    if censored:
        stages.append(("savings+2opt", None, ops, True))
        stages.append(("savings+2opt+or-opt", None, ops, True))
    else:
        base_ops = ops
        tour2, ops2, censored2 = two_opt(pts, tour, a.budget)
        stages.append(("savings+2opt", tour2, base_ops + ops2, censored2))
        if censored2:
            stages.append(("savings+2opt+or-opt", None,
                           base_ops + ops2, True))
        else:
            tour3, ops3, censored3 = or_opt(pts, tour2, a.budget)
            stages.append(("savings+2opt+or-opt", tour3,
                           base_ops + ops2 + ops3, censored3))
    rows = []
    for name, tour, ops, censored in stages:
        if censored or tour is None:
            rows.append((name, "censored", ops, None))
            continue
        tour_length = length(pts, tour)
        if not verified_tour(pts, tour):
            rows.append((name, f"tour={tour_length:.2f}", ops, 1.0))
        elif exact_censored:
            rows.append((name, f"tour={tour_length:.2f}", ops, None))
        elif opt == 0:
            rows.append((name, f"tour={tour_length:.2f}", ops,
                         0.0 if tour_length == 0 else 1.0))
        else:
            rows.append((name, f"tour={tour_length:.2f}", ops,
                         (tour_length - opt) / opt))
    if exact_censored:
        rows.append(("exact(reference)", "censored", eops, None))
    else:
        rows.append(("exact(reference)", f"tour={opt:.2f}", eops, 0.0))
    print(f"problem: {a.problem}  cities={len(pts)}  "
          f"optimum={'unmeasured' if exact_censored else format(opt, '.4f')}")
    report(rows, a.delta_max)

if __name__ == "__main__":
    main()
