# Deficiency Equation — Runnable Success/Failure Examples

Self-contained scripts anyone can run and re-run. No dependencies beyond
Python 3. Each folder holds only `run.py` (the script) and `problem.txt`
(the problem text to try it on). No experiment records or precomputed
results are included: every number you see is produced by your own run.
Every run compares inclinations on **one instance** and labels each
**SUCCESS**, **FAILURE**, or **CENSORED** at the allowed deficiency you
set. Inclinations are methods compared, not cases: their split on one
instance is a demonstration, not a rate.

The equation: `G = (mu, gamma, A, delta_max, pi)` — inclination, goal,
archive, allowed deficiency fixed from outside before measuring, context.
An inclination succeeds on the instance when its measured deficiency
`delta <= delta_max`; efficiency `eta = 1 - delta`. Default
`delta_max = 0.0001` (0.01%, efficiency 99.99%).

## Run everything

```bash
python3 run_all.py                    # all examples at delta_max = 0.01%
python3 run_all.py --delta-max 0.67   # same problems, deficiency line at 67%
python3 run_all.py --budget 1000      # stop each method at 1000 counted ops
python3 test_examples.py              # verify scripts, censoring, rejections
```

## Run one example

| folder | problem type | command |
|---|---|---|
| sat | SAT (satisfiability) | `cd sat && python3 run.py` |
| unsat | UNSAT (unsatisfiability) | `cd unsat && python3 run.py` |
| knapsack | Knapsack | `cd knapsack && python3 run.py` |
| subset-sum | Subset-sum | `cd subset-sum && python3 run.py` |
| tsp | TSP (travelling salesman) | `cd tsp && python3 run.py` |
| graph-colouring | Graph colouring | `cd graph-colouring && python3 run.py` |
| exact-cover | Exact cover | `cd exact-cover && python3 run.py` |
| sudoku | Sudoku | `cd sudoku && python3 run.py` |

Options per script:
`python3 run.py [problem.txt] [--delta-max X] [--budget OPS]`.
Try your own problem: copy a folder, replace `problem.txt` keeping the
format described in its header comment and in the script, and re-run. Try
another line: `python3 run.py --delta-max 0.01` (1%) or
`python3 run.py --delta-max 0.67` (67%) and watch inclinations move
between FAILURE and SUCCESS. Try a budget:
`python3 run.py --budget 1000` and watch methods that reach it become
CENSORED — neither success nor failure, counted in the
`censored_fraction` printed beside every verdict table.

## How delta is measured here

- Optimisation types (knapsack, subset-sum, TSP): value deficiency against
  the exact optimum computed by the script's reference solver. When the
  reference solver itself is censored by the budget, deficiency is
  unmeasured and the rows read CENSORED, not SUCCESS.
- Decision types (SAT, UNSAT, colouring, exact cover, Sudoku): effort
  deficiency `max(0, 1 - reference_ops/ops)`. The reference here is a
  **spread reference** — the fewest operations among the tested
  inclinations on the same instance — so it measures spread inside the
  tested set, not distance to the strongest known method. The best tested
  inclination reads delta = 0 by construction; that is not a frontier
  result. A wrong or unverified verdict is delta = 1.
- Every result is verified independently of the inclination that produced
  it: a SAT witness is checked clause by clause, a colouring edge by
  edge, a cover element by element, a Sudoku grid unit by unit, and
  decision inclinations must agree on the verdict.
- Operations are counted by the declared model in each script, not wall
  time. The budget counts the same operations and stops the method when
  it is exceeded.
- Input is read strictly. SAT and UNSAT take strict DIMACS: a
  `p cnf V C` header, then C clauses of plain integer literals each ended
  by `0`; an empty clause (a lone `0`) makes the formula UNSAT. A
  truncated clause, a count that disagrees with the header, or a literal
  outside the declared variables is rejected with an error, never solved
  as a different problem.
