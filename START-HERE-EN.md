# Start Here — Domain Expansion: Super Intelligence

One question first. You have a problem, several ways to solve it, and a
limit on how wrong or how wasteful the answer may be. Which way do you
choose, and how would you know the choice was right?

This skill answers with an equation. Declare the goal, the inclination
that chooses each next step, the prior cases you may reuse, the permitted
deficiency fixed before measuring, and the context:

$$G=(\mu,\gamma,A,\delta_{\max},\pi)$$

Then measure every candidate method on the same cases, verify each result
independently of the method that produced it, and choose the least-effort
verified method whose deficiency $\delta$ stays inside $\delta_{\max}$.
Cases stopped by a declared budget are censored — neither success nor
failure — and their fraction is reported beside $\delta$, always.

## Try it in one minute

```bash
cd examples
python3 run_all.py                 # eight famous problems, delta_max = 0.01%
python3 run_all.py --delta-max 0.67
python3 run_all.py --budget 1000   # watch methods become CENSORED
python3 test_examples.py           # the measurement attacks itself
```

Each example compares inclinations on one instance and prints SUCCESS,
FAILURE, or CENSORED per inclination, with the censored fraction beside
the verdicts. One instance is a demonstration, not a rate.

## Where to go next

- [SKILL.md](SKILL.md) — the skill itself: declaration before work,
  coefficients, measuring deficiency, censored cases, repair until it
  works, invalid measurements, and the losing tests that can retire it.
- [examples/README-EN.md](examples/README-EN.md) — how deficiency is
  measured in the runnable examples, and what their reference means.
- [guides/README.md](guides/README.md) — the same equation mapped onto
  ten fields, from programming to logistics.
- [TRY-AND-AVOID-EN.md](TRY-AND-AVOID-EN.md) — what to try, and the
  measurements that do not count.
- [RECORDS-INDEX.md](RECORDS-INDEX.md) — what is inside the records
  archive, session by session.
- [MANIFEST.txt](MANIFEST.txt) — sha256 of every file in this repository.

Reservation, once: the guides map fields into the equation and carry no
measured cases yet, and the skill's losing tests in
[SKILL.md](SKILL.md) are declared and waiting to be run. Everything else
here is complete in its declared scope: declare your equation, fix
$\delta_{\max}$ before you measure, run your cases, and bring back what
happened — a selection that held, or one that broke, with its denominator
and censored fraction beside it.

My deficiency is that I cannot try this for you, so try it yourself on a
problem whose answer matters to you.
