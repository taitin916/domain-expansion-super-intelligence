#!/usr/bin/env python3
"""Run every example in this package.

Usage: python3 run_all.py [--delta-max 0.67] [--budget OPS]
"""
import argparse
import os
import subprocess
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--delta-max", type=float, default=0.0001)
    p.add_argument("--budget", type=int, default=None,
                   help="effort budget in counted operations; methods that "
                        "exceed it are censored, not failed")
    a = p.parse_args()
    if not 0 <= a.delta_max <= 1:
        p.error('--delta-max must be a fraction in [0, 1] '
                '(0.0001 = 0.01%, 0.01 = 1%, 0.67 = 67%)')
    if a.budget is not None and a.budget < 0:
        p.error('--budget must be nonnegative')
    root = os.path.dirname(os.path.abspath(__file__))
    for slug in sorted(d for d in os.listdir(root)
                       if os.path.exists(os.path.join(root, d, "run.py"))):
        print("=" * 72)
        print(slug)
        cmd = [sys.executable, "run.py", "--delta-max", str(a.delta_max)]
        if a.budget is not None:
            cmd += ["--budget", str(a.budget)]
        subprocess.run(cmd, cwd=os.path.join(root, slug), check=True)


if __name__ == "__main__":
    main()
