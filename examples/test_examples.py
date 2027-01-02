#!/usr/bin/env python3
"""Verify every example, and attack the measurement itself.

Each example must run deterministically, print SUCCESS and FAILURE at
delta_max=0.01%, censor every inclination at --budget 0 with a censored
fraction of 1, and reject a delta-max outside [0, 1]. Malformed inputs
must end in a clean rejection, never in a verdict about a different
problem: an empty DIMACS clause is UNSAT, a truncated clause is rejected,
a zero-weight knapsack item is rejected, and conflicting Sudoku givens
are unsolved. No stored results are used.

Usage: python3 test_examples.py
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
FAILED = []


def run(slug, *args, problem_text=None):
    d = os.path.join(ROOT, slug)
    cmd = [sys.executable, "run.py"]
    tmp = None
    if problem_text is not None:
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".txt", delete=False, encoding="utf-8")
        tmp.write(problem_text)
        tmp.close()
        cmd.append(tmp.name)
    cmd.extend(args)
    try:
        return subprocess.run(cmd, cwd=d, capture_output=True, text=True,
                              timeout=300)
    finally:
        if tmp is not None:
            os.unlink(tmp.name)


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    if not condition:
        FAILED.append(name)
    print(name, status, detail if not condition else "")


def main():
    slugs = sorted(d for d in os.listdir(ROOT)
                   if os.path.exists(os.path.join(ROOT, d, "run.py")))
    for slug in slugs:
        out = run(slug)
        out2 = run(slug)
        check(f"{slug} runs", out.returncode == 0, out.stderr[-400:])
        check(f"{slug} success+failure",
              "SUCCESS" in out.stdout and "FAILURE" in out.stdout)
        check(f"{slug} deterministic", out.stdout == out2.stdout)
        check(f"{slug} denominator named",
              "instances: 1" in out.stdout
              and "censored_fraction:" in out.stdout)
        censored = run(slug, "--budget", "0")
        check(f"{slug} budget censors",
              censored.returncode == 0
              and "CENSORED" in censored.stdout
              and "censored_fraction: 1.0000" in censored.stdout
              and "SUCCESS" not in censored.stdout,
              censored.stdout[-400:] + censored.stderr[-400:])
        for bad in ("nan", "inf", "-0.1", "1.1"):
            rejected = run(slug, "--delta-max", bad)
            check(f"{slug} delta-max {bad} rejected",
                  rejected.returncode != 0
                  and "SUCCESS" not in rejected.stdout)

    # Attacks: lying and malformed inputs.
    empty_clause = run("sat", problem_text="p cnf 1 2\n1 0\n0\n")
    check("sat empty clause is UNSAT",
          empty_clause.returncode == 0
          and "verdict=UNSAT" in empty_clause.stdout,
          empty_clause.stdout + empty_clause.stderr)
    truncated = run("sat", problem_text="p cnf 1 1\n1\n")
    check("sat truncated clause rejected",
          truncated.returncode != 0 and "SUCCESS" not in truncated.stdout)
    wrong_count = run("sat", problem_text="p cnf 1 2\n1 0\n")
    check("sat clause count mismatch rejected",
          wrong_count.returncode != 0)
    leading_zero = run("sat", problem_text="p cnf 1 1\n01 0\n")
    check("sat leading-zero literal rejected",
          leading_zero.returncode != 0)
    zero_weight = run("knapsack",
                      problem_text="capacity 10\n0 5\n3 4\n")
    check("knapsack zero weight rejected", zero_weight.returncode != 0)
    conflict = run("sudoku", problem_text=(
        "11.......\n" + ".........\n" * 8))
    check("sudoku conflicting givens unsolved",
          conflict.returncode == 0
          and "verdict=solved=False" in conflict.stdout,
          conflict.stdout + conflict.stderr)
    self_loop = run("graph-colouring",
                    problem_text="colours 2\n0 0\n0 1\n")
    check("colouring self-loop uncolourable",
          self_loop.returncode == 0
          and "verdict=2-colourable=False" in self_loop.stdout,
          self_loop.stdout + self_loop.stderr)

    print("ALL PASS" if not FAILED else f"{len(FAILED)} FAILED: {FAILED}")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
