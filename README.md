<div align="center">

# Domain Expansion: Super Intelligence

### Compare methods for a problem under a permitted deficiency fixed in advance.

[![Skill](https://img.shields.io/badge/skill-domain--expansion--super--intelligence-7c3aed)](#install) [![Examples](https://img.shields.io/badge/examples-runnable-16a34a)](#runnable-examples) [![License](https://img.shields.io/badge/license-CC0%201.0-lightgrey)](LICENSE)

`SAT` · `UNSAT` · `Knapsack` · `Subset Sum` · `TSP` · `Graph Colouring` · `Exact Cover` · `Sudoku`

</div>

---

## What this skill does

Give it a problem type, candidate methods, and a permitted deficiency fixed
before measuring. It verifies each method's results, measures deficiency and
effort, and selects the least-effort admissible method. Success and failure
cases are kept in separate archives.

## The equation

$$G=(\mu,\gamma,A,\delta_{\max},\pi)$$

- $\mu$ — inclination: the policy that chooses the next action, branch,
  ordering, polarity, step, or candidate.
- $\gamma$ — goal: the result that counts as a solution and the rule for
  judging it.
- $A$ — prior cases: stored instances, solutions, failures, witnesses, and
  measurements available before solving.
- $\delta_{\max}$ — permitted deficiency: the largest deficiency accepted
  for this problem, fixed before results are measured.
- $\pi$ — context: constraints, representation, input form, resource limits,
  and other coordinates that define the case being solved.

For a case $x$ and candidate methods $M$, choose

$$m^*=\arg\min_{m\in M} C(m,x,A)
\quad\text{subject to}\quad
\delta(m,x)\le\delta_{\max}\ \text{and}\ V(m,x)=1.$$

That is: choose the least-effort verified method inside a permitted
deficiency. Verification and the deficiency limit come first; effort decides
only among admissible methods. If no method is admissible, report that and
the smallest measured deficiency; do not change $\delta_{\max}$ during the
same measurement.

`delta-max` has one meaning everywhere: the permitted deficiency, a fraction
in [0, 1] — `0.0001` = 0.01%, `0.01` = 1%, `0.67` = 67%. An effort budget,
when needed, is the separate `--budget` argument.

Effort deficiency in this version is $\delta_{effort}=1-C_{ref}/C$, where
$C_{ref}$ is the strongest known method for the problem type (e.g. CDCL for
SAT), not only the best of the tested set. Earlier records used
$C/C_{ref}-1$; the two forms are not the same number.

## Install

Download [`SKILL.md`](SKILL.md) and add it to your custom skills folder,
keeping the name `SKILL.md`, or download the packaged skill file
[`domain-expansion-super-intelligence.skill`](domain-expansion-super-intelligence.skill), or clone the repository:

```bash
git clone https://github.com/taitin916/domain-expansion-super-intelligence.git
cd domain-expansion-super-intelligence
```

## Guides by field

Ten guides map the same equation onto different fields — programming websites and features, algorithms, machine learning, scientific computing, physics, chemistry and materials, biology and genomics, medicine and health systems, robotics and engineering, and logistics, energy, and operations:

**[Read the guides](guides/README.md)**

## Runnable examples

The examples live in [`examples/`](examples/), one folder per problem type, each with
`run.py` and `problem.txt`:

```bash
cd examples
python run_all.py
python test_examples.py
cd sat && python run.py problem.txt --delta-max 0.0001
```

`--delta-max` outside [0, 1] is rejected with an error. `--budget` sets an
optional effort budget in operations, separate from `delta-max`.

| Problem | Candidate methods compared |
| --- | --- |
| SAT / UNSAT | DPLL inclinations (majority, Jeroslow-Wang, first, random) |
| Knapsack | Greedy by density / value / weight vs exact optimum |
| Subset Sum | Greedy descending / ascending vs exact best possible |
| TSP | Nearest, savings, +2-opt, +Or-opt vs exact optimum |
| Graph Colouring | DSATUR, degree, input order, random |
| Exact Cover | MRV, first, max-degree |
| Sudoku | MRV vs first-cell |

An UNSAT certificate needs a complete method (DPLL / CDCL), which is what
the examples use. Local search cannot certify UNSAT.

## Reference implementation

[`scripts/deficiency_equation.py`](scripts/deficiency_equation.py) implements decision and objective
deficiency, aggregate deficiency, Wilson intervals, $E=1+R$, effort ratio
and loss, repeated-case mean effort and breakeven, constrained method
selection, and the success test $\delta\le\delta_{\max}$.

```bash
python -m unittest discover -s scripts
```

## Output package

- Selected method per case type, or a statement that none was admissible
- Comparison table: cases, failures, $\delta$, $\eta=1-\delta$, median and
  mean effort $C$, effort ratio and loss
- Separate success and failure tables with identical columns
- Measurement conditions: cases, sizes, effort unit, reference, verification
  rule; effort measured at three or more instance sizes

## Untested idea: local search by deficiency

A weighted sum of per-requirement shortfalls,
$D(x;G,w)=\sum_i w_i d_i(x,G)$, could guide local search toward a goal.
This idea has no experiments yet and is not part of the measured equation
above.

## Related work

- **Algorithm selection problem (Rice, 1976)** — choosing the best algorithm
  per instance; this skill adds a deficiency limit fixed from outside before
  measuring.
- **SAT portfolio solvers such as SATzilla** — predict the best solver per
  instance; this skill adds separate success and failure archives.
- **Memoization / caching** — reuse stored results; this skill adds an
  archive of rejected cases, kept and priced like accepted ones.
- **Oracle worlds (Baker–Gill–Solovay, 1975)** — relativized complexity
  separations; this skill adds losing tests that can retire its own
  selections.

## Repository contents

| File | What it is |
| --- | --- |
| [`SKILL.md`](SKILL.md) | The skill: equation, coefficients, procedure, losing tests |
| [`domain-expansion-super-intelligence.skill`](domain-expansion-super-intelligence.skill) | The packaged skill file, ready to install |
| [`VERSION.md`](VERSION.md) | Skill name and `SKILL.md` sha256 |
| [`scripts/`](scripts/) | Reference implementation and its tests |
| [`examples/`](examples/) | Runnable famous-problem examples |
| [`guides/`](guides/) | Ten field guides: programming, science, engineering, operations |
| [`deficiency-records-20261222.zip`](deficiency-records-20261222.zip) | Revised experiment records: 12 sessions |
| [`START-HERE-EN.md`](START-HERE-EN.md) · [`START-HERE-AR.md`](START-HERE-AR.md) | One question first: the equation, a one-minute run, where to go next |
| [`TRY-AND-AVOID-EN.md`](TRY-AND-AVOID-EN.md) · [`TRY-AND-AVOID-AR.md`](TRY-AND-AVOID-AR.md) | What to try, and the measurements that do not count |
| [`RECORDS-INDEX.md`](RECORDS-INDEX.md) | The records archive, session by session |
| [`MANIFEST.txt`](MANIFEST.txt) | sha256 of every file in this repository |
| [`LICENSE`](LICENSE) | CC0 1.0 — public domain, shared knowledge |

## License

[CC0 1.0 Universal](LICENSE) — public domain. Use it, share it, build on it.

Related repository: [P-vs-NP](https://github.com/taitin916/P-vs-NP) — the door: the thesis, the papers, and the closing essay.


## Current version — النسخة الحالية

Version of 2027-01-02. The skill declares its equation before work,
freezes the declaration with a prediction and a losing condition, reports
the censored fraction beside $\delta$ always, and repairs symptom and
cause together without relaxing $\delta_{\max}$ backward. The examples
stop at a declared `--budget` and read CENSORED, verify every result
independently, name their spread reference as spread, and reject
malformed input instead of solving a different problem.

Start with one question in [START-HERE-EN.md](START-HERE-EN.md) ·
[START-HERE-AR.md](START-HERE-AR.md), then
[TRY-AND-AVOID-EN.md](TRY-AND-AVOID-EN.md) ·
[TRY-AND-AVOID-AR.md](TRY-AND-AVOID-AR.md). The records archive is
indexed in [RECORDS-INDEX.md](RECORDS-INDEX.md), and every file's sha256
is in [MANIFEST.txt](MANIFEST.txt).

Reservation, once: the guides map fields into the equation and carry no
measured cases yet, and the skill's losing tests are declared in
[SKILL.md](SKILL.md) and waiting to be run. Declare your equation, fix
$\delta_{\max}$ before you measure, run your cases, and bring back what
happened, with its denominator and censored fraction beside it.

---

## A note — ملاحظة

This is not an attempt to win any prize. This is an attempt to spread knowledge and benefit for humanity, and nothing more.

هذه ليست محاولة لكسب اي جائزة.. هذه محاولة لنشر العلم والمنفعة للانسانية وليس اكثر.
