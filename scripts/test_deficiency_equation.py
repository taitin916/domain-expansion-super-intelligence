import unittest

from deficiency_equation import (
    Measurement, aggregate_deficiency, aggregate_with_censoring,
    censored_fraction, declaration_hash, repeated_case_breakeven,
    repeated_case_mean_effort, deficiency_decision, deficiency_maximization,
    deficiency_minimization, effort, effort_deficiency, effort_loss,
    select_method, success, wilson_interval,
)


class DeficiencyEquationTests(unittest.TestCase):
    def test_decision_and_objective_deficiency(self):
        self.assertEqual(deficiency_decision(True, True), 0.0)
        self.assertEqual(deficiency_decision(True, False), 1.0)
        self.assertAlmostEqual(deficiency_maximization(9999, 10000), 0.0001)
        self.assertAlmostEqual(deficiency_minimization(10001, 10000), 0.0001)

    def test_sat_001_percent_arithmetic(self):
        delta = aggregate_deficiency([0.0] * 9999 + [1.0])
        self.assertAlmostEqual(delta, 0.0001)
        self.assertTrue(success(delta))
        self.assertAlmostEqual(1 - delta, 0.9999)
        lo, hi = wilson_interval(1, 10000)
        self.assertLess(lo, delta)
        self.assertGreater(hi, delta)

    def test_effort_and_repeated_cases(self):
        self.assertEqual(effort(0), 1.0)
        self.assertEqual(effort(2.5), 3.5)
        self.assertAlmostEqual(effort_loss(125, 100), 0.25)
        self.assertAlmostEqual(repeated_case_mean_effort(100, 5, 20), 9.75)
        self.assertEqual(repeated_case_breakeven(100, 5, 40), 3)
        self.assertIsNone(repeated_case_breakeven(100, 40, 40))

    def test_constrained_selection(self):
        rows = [Measurement("fast-lossy", 0.001, 10),
                Measurement("exact-slow", 0.0, 100),
                Measurement("within-limit", 0.0001, 50)]
        self.assertEqual(select_method(rows, 0.0001).method, "within-limit")
        self.assertIsNone(select_method([rows[0]], 0.0))

    def test_effort_deficiency_form_and_clamp(self):
        self.assertAlmostEqual(effort_deficiency(200, 100), 0.5)
        self.assertEqual(effort_deficiency(100, 100), 0.0)
        # Cheaper than the reference: clamped at zero, never negative.
        self.assertEqual(effort_deficiency(50, 100), 0.0)
        self.assertEqual(effort_deficiency(0, 100), 0.0)
        with self.assertRaises(ValueError):
            effort_deficiency(100, 0)
        with self.assertRaises(ValueError):
            effort_deficiency(-1, 100)
        with self.assertRaises(ValueError):
            effort_deficiency(float("inf"), 100)

    def test_censored_cases_stay_out_of_delta(self):
        agg = aggregate_with_censoring([0.0, 0.0, 1.0], censored=1)
        self.assertAlmostEqual(agg.deficiency, 1 / 3)
        self.assertAlmostEqual(agg.censored_fraction, 0.25)
        self.assertEqual((agg.observed, agg.censored, agg.cases), (3, 1, 4))
        # Every case censored: delta is unmeasured, not zero.
        agg = aggregate_with_censoring([], censored=5)
        self.assertIsNone(agg.deficiency)
        self.assertEqual(agg.censored_fraction, 1.0)
        self.assertEqual(censored_fraction(0, 10), 0.0)
        with self.assertRaises(ValueError):
            aggregate_with_censoring([], censored=0)
        with self.assertRaises(ValueError):
            censored_fraction(11, 10)

    def test_censored_method_is_never_selected(self):
        rows = [Measurement("censored-cheap", 0.0, 1, censored=True),
                Measurement("measured", 0.0, 100)]
        self.assertEqual(select_method(rows, 0.0001).method, "measured")
        self.assertIsNone(select_method(rows[:1], 0.0001))

    def test_measurement_rejects_impossible_values(self):
        with self.assertRaises(ValueError):
            Measurement("bad", 1.5, 10)
        with self.assertRaises(ValueError):
            Measurement("bad", float("nan"), 10)
        with self.assertRaises(ValueError):
            Measurement("bad", 0.0, -1)

    def test_declaration_hash_freezes_factors(self):
        declaration = {"gamma": "verdict", "delta_max": 0.0001,
                       "mu": ["majority", "first"]}
        same = {"mu": ["majority", "first"], "delta_max": 0.0001,
                "gamma": "verdict"}
        self.assertEqual(declaration_hash(declaration),
                         declaration_hash(same))
        moved = dict(declaration, delta_max=0.01)
        self.assertNotEqual(declaration_hash(declaration),
                            declaration_hash(moved))


if __name__ == "__main__":
    unittest.main()
