---
name: domain-expansion-super-intelligence
description: "Use to compare candidate methods for a problem type under a permitted deficiency fixed in advance, verify results, report censored cases beside deficiency, and select the least-effort admissible method."
---

# Domain Expansion: Super Intelligence

Use this skill only to formulate, solve, compare, and measure problem-solving
methods. The problem may be a decision, optimization, search, construction,
or repeated-case problem.

## 1. Equation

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

Verification and the deficiency limit come first. Effort decides only among
admissible methods. If no method is admissible, report that result and the
smallest measured deficiency; do not change $\delta_{\max}$ during the same
measurement.

Two deficiencies are kept apart. The deficiency of specification is the
scope a question carries when it selects part of knowledge; it remains even
when the work inside that scope is complete. The deficiency of achievement
is failure inside the declared limits; it can reach zero. A result is
complete in its declared scope when achievement deficiency is inside
$\delta_{\max}$ and verification passes — the scope is stated once, beside
the result, and does not turn the result into a partial one.

## 2. Declaration before work

Freeze the declaration before any run, and keep it beside the result:

- the equation $G=(\mu,\gamma,A,\delta_{\max},\pi)$ and the required result;
- case space $X$, candidate methods $M$, and which single factor moves;
- $\kappa$ — who or what tries the result in reality and verifies it,
  independently of the method that produced it;
- reference effort $C_{ref}$, reference value $f^*$, effort unit and
  counting rule, zero guard $\epsilon$;
- number of cases $N$, presentations $r$ for repeated cases, and the effort
  budget, when one is set, as a limit separate from $\delta_{\max}$;
- the prediction, and the losing condition: the measured outcome under
  which the selection, or this skill's direction, is given up.

Before measuring a discovery, run one calibration problem from the same
family on the plain method alone, outside the result. If calibration
already yields the verdict and the full load-bearing step, the problem is
known, not a discovery: mark it known or replace it. Given facts supply
tools; they do not supply the load-bearing step.

After the run, compare declared against actual, factor by factor. A
declaration edited after results are seen is a new declaration, and the
measurement starts again under it.

## 3. Coefficients

Measure or compute after solving:

- $\delta$ — deficiency, dimensionless and normally in $[0,1]$
- $\eta=1-\delta$ — efficiency
- $C$ — effort in one declared unit, such as operations, nodes, checks, or
  recognitions
- $\rho=C/C_{ref}$ — effort ratio
- $\lambda=\max(0,\rho-1)$ — effort loss
- $R$ — reprocessing beyond the first necessary step
- $E=1+R$ — total boundary effort; $R=0$ gives $E=1$
- $V\in\{0,1\}$ — independent verification result
- $f(m,x)$ — achieved value
- $f^*(x)$ — exact optimum or named reference value
- $C_{first}$ — effort for a first presentation
- $C_{rec}$ — effort to recognize and reuse a prior case
- $C_{resolve}$ — effort to solve the case again
- censored fraction — the share of cases stopped by the declared budget
  before a verdict, reported beside $\delta$ always

Report every rate with its denominator, criterion, and measurement
conditions. Cases are instances. Methods and inclinations compared on one
instance are not cases, and their split is not a rate: one instance is a
demonstration, named as one instance beside its verdicts.

## 4. Measuring deficiency

### Decision problems

For each case:

$$\delta_i=
\begin{cases}
0,&\text{correct and independently verified}\\
1,&\text{otherwise}
\end{cases}$$

An UNSAT certificate needs a complete method (DPLL / CDCL); local search
cannot certify UNSAT. An invalid witness, an unverified result, and a wrong
verdict each give $\delta_i=1$. A case stopped by the declared budget is
censored: it is neither correct nor wrong, it does not enter $\delta$, and
it is counted in the censored fraction beside $\delta$. Across $N$ cases
with $N_c$ censored:

$$\delta=\frac{1}{N-N_c}\sum_{i\ \text{observed}}\delta_i,
\qquad
\text{censored fraction}=\frac{N_c}{N},
\qquad \eta=1-\delta.$$

When every case is censored, $\delta$ is unmeasured, not zero. One failure
in $10{,}000$ observed verified cases gives $\delta=0.01\%$ and
$\eta=99.99\%$. Report a Wilson interval with decision rates, on the
observed denominator.

### Maximization

$$\delta(m,x)=
\max\left(0,\frac{f^*(x)-f(m,x)}{\max(|f^*(x)|,\epsilon)}\right).$$

### Minimization

$$\delta(m,x)=
\max\left(0,\frac{f(m,x)-f^*(x)}{\max(|f^*(x)|,\epsilon)}\right).$$

When $f^*$ is unknown, name the reference value used in its place. When the
reference itself is censored, value deficiency is unmeasured for every
method on that case; report the case as censored, not as success.

### Effort deficiency

When effort itself is part of the measured deficiency, declare this form
before solving:

$$\delta=\max(\delta_{\text{value}},\delta_{\text{effort}}),
\qquad
\delta_{\text{effort}}=\max\left(0,\,1-\frac{C_{ref}}{C}\right).$$

The clamp at zero is part of the form: a method cheaper than the reference
has effort deficiency zero, and its saving is reported by the ratio $\rho$,
not by a negative deficiency.

$C_{ref}$ is the strongest known method for the problem type (e.g. CDCL for
SAT), not only the best of the tested set. When the reference is the best
of the tested set, the number measures spread inside the set, not distance
to the frontier: name it a spread reference wherever it is reported, and do
not read $\delta=0$ for the best tested method as meeting a frontier line.
The two references give different quantities under the same symbol; a
measurement declares which one it used.

Report mean deficiency, median deficiency, maximum deficiency, success
count, failure count, and censored count with its fraction. Keep success
and failure cases in separate tables with identical columns, and censored
cases in their own table with the same columns.

## 5. Repeated cases

Mean effort per presentation is

$$\bar C_A(r)=\frac{C_{first}+(r-1)C_{rec}}{r}.$$

The first presentation pays the full solving effort. Reuse begins only when
the case is recognized and its stored result is verified for the current
context.

The breakeven presentation count is the smallest integer $r$ satisfying

$$C_{first}+(r-1)C_{rec}\le rC_{resolve}.$$

If $C_{rec}\ge C_{resolve}$ and $C_{first}>C_{resolve}$, reuse does not
break even under this accounting. Store a prior case when its expected
saved effort exceeds recognition and storage effort. A stored failure
remains a failure case; an unrecognized case is solved as a new case. The
archive keeps rejected cases priced like accepted ones: a rejected key
remembers its maker, and recognition of what was refused is itself stored
knowledge.

## 6. Procedure

1. Define the problem, case space $X$, input representation, and context
   $\pi$.
2. State the goal $\gamma$ and the exact condition for a solution.
3. Declare each inclination $\mu$ and candidate method $m\in M$.
4. Declare the prior-case rule $A$, fix $\delta_{\max}$, and name $\kappa$,
   the verifier.
5. Declare the effort unit and counting rule for $C$, and the budget when
   one is set.
6. Name the reference effort $C_{ref}$ and reference value $f^*$, and say
   whether the reference is the strongest known method or a spread
   reference inside the tested set.
7. Freeze the declaration, with prediction and losing condition, before
   the first run. Run the calibration problem outside the result.
8. Solve the same cases with every candidate method, inside the budget.
   A method that reaches the budget stops and its case is censored.
9. Verify each result independently of the method that produced it.
10. Compute $\delta$, censored fraction, $\eta$, $C$, $\rho$, $\lambda$,
    and success, failure, and censored counts, each with its denominator.
11. For repeated cases, measure $r=1,2,5,20,100$ and report the first
    presentation separately.
12. Test changed representations, mutated cases, incorrect stored results,
    and stale prior cases before relying on reuse. Attack the measurement
    itself: malformed input, a forged witness, and a lying method must end
    in rejection or $\delta=1$, never in a verdict about a different
    problem than the one supplied.
13. Measure $C$ at three or more instance sizes and report how effort
    grows with size.
14. Choose the least-effort verified method satisfying
    $\delta\le\delta_{\max}$ for each case type. A censored method is not
    admissible and not failed; it is unmeasured at this budget.

A nomination record is

$$(\text{case type},\mu,\gamma,A,\delta_{\max},\pi,\kappa,C,\delta,
\text{censored fraction},\rho,\lambda,V,r).$$

## 7. Repair until it works

When a measured result misses its line, repair in rounds. Each round
declares what changes, and one factor moves at a time.

- Repair the symptom and the cause together: the problem as it appears,
  and the condition that produced it. A repair that hides the symptom
  while the cause stands is not a repair.
- $\delta_{\max}$ does not relax backward inside a repair. Widening the
  permitted deficiency to meet a result ends the measurement; a wider line
  is a new declaration with a new prediction.
- Keep two records for every round: what was declared before the round,
  and what was found when the result was tried. The distance between the
  two records is where deficiency is studied.
- A round that fails is kept in the failure archive with its declaration,
  priced like a success. The next round starts from both archives.
- Stop when the result verifies inside $\delta_{\max}$ at the declared
  budget, or when the losing condition is met and the direction is given
  up by its own declared rule.

## 8. Reference implementation

`scripts/deficiency_equation.py` implements decision and objective
deficiency, effort deficiency, aggregate deficiency with censoring, Wilson
intervals, $E=1+R$, effort ratio and loss, repeated-case mean effort and
breakeven, constrained method selection that excludes censored methods, the
success test $\delta\le\delta_{\max}$, and a declaration hash that freezes
a declared equation before a run.

Run its tests from this skill folder:

```bash
python3 -m unittest discover -s scripts
```

## 9. Result

Return:

- the declared equation $G$ and the frozen declaration beside the actual
  measurement, factor by factor
- the selected method for each case type, or a statement that no method
  was admissible
- a comparison table with cases, failures, censored count and fraction,
  $\delta$, $\eta$, median and mean $C$, $\rho$, and $\lambda$
- separate success, failure, and censored tables
- a graph comparing the measured cases
- the measurement conditions: cases, sizes, effort unit, reference and
  its kind, budget, and verification rule

## 10. Invalid measurements

- Changing $\delta_{\max}$ after seeing results, or relaxing it backward
  during repair.
- Selecting a method outside the deficiency limit because it uses less
  effort.
- Reporting a rate without its denominator or criterion, or counting
  methods compared on one instance as cases.
- Counting a censored case as success or as failure, or reporting
  $\delta$ without the censored fraction beside it.
- Presenting a spread reference, the best of the tested set, as distance
  to the strongest known method.
- Mixing effort units or counting recognition as zero effort.
- Hiding first-presentation or setup effort inside repeated-case savings.
- Reusing a stored result without checking that it fits the current case
  and context.
- Comparing with a weak reference when a stronger applicable reference is
  available, without naming the reference used.
- Omitting failure or censored cases from the result.
- Repairing the symptom while leaving the cause standing.

## 11. Losing tests

The skill remains a candidate until these tests are run:

1. **Selection:** on at least ten declared problem families, ordinary
   comparison against a strong reference reaches the same selections with
   less operator effort in at least half the families.
2. **Prediction:** selections from a first sample fail the declared
   $\delta_{\max}$ on a fresh sample more often than the reported Wilson
   interval allows.
3. **Reuse:** storing every case or storing no case gives lower total
   measured effort than the storage rule across $r=1,2,5,20,100$.
4. **Scale:** the method selected at a small size exceeds $\delta_{\max}$
   at a larger size.
5. **Reproduction:** the same declared cases, scripts, and measurement
   rules do not reproduce the reported $\delta$, censored fraction,
   $\eta$, and selections.
