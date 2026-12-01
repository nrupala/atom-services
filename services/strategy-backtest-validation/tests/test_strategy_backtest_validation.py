import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from strategy_backtest_validation import evaluate, stamp  # noqa: E402

VALIDATED = {
    "strategy": "Momentum rotation v3",
    "harness": {"deterministic_runs": True,
                "data_snapshots_versioned": True,
                "point_in_time_universe": True,
                "look_ahead_used": False,
                "realistic_fills_modeled": True},
    "protocol": {"hypothesis_stated": True,
                 "in_sample_reported": True,
                 "out_of_sample_reported": True,
                 "holdout_untouched_until_end": True,
                 "walk_forward_reported": True,
                 "reported_side_by_side": True},
    "costs": {"commissions_modeled": True,
              "spreads_modeled": True,
              "slippage_modeled": True,
              "borrow_modeled": True,
              "financing_modeled": True,
              "taxes_material": True,
              "taxes_modeled": True,
              "costs_skipped": False},
    "overfit": {"parameter_sensitivity_shown": True,
                "sensitivity_shows_smooth_plateau": True,
                "parameter_count": 6,
                "observation_count": 1200,
                "best_of_n_disclosed": True,
                "curve_fit_parameters_used": False},
    "fragility": {"single_name_dominance_checked": True,
                  "regime_dependence_checked": True,
                  "capacity_liquidity_checked": True},
    "paper": {"period_or_fill_count_defined": True,
              "completed": True,
              "waived": False,
              "live_vs_model_compared": True},
    "monitoring": {"divergence_tracked": True,
                   "kill_criteria_defined_before_scaling": True,
                   "kill_criteria_cover_all_three": True},
    "house_gates": {"explicit_confirmation_for_live_trades": True,
                    "max_planned_trade_usd": 1500,
                    "clear_yes_for_trades_over_500": True,
                    "backtest_used_as_sole_live_confirmation": False},
}


class VerdictTests(unittest.TestCase):
    def test_validated_manifest_is_validated(self):
        """Compute v = evaluate(copy.deepcopy(VALIDATED)); assert v['verdict'] == 'VALIDATED'; assert
        all((s == 'pass' for s in v['sections'].values())) is truthy; assert len(v['checks']) == 36."""
        v = evaluate(copy.deepcopy(VALIDATED))
        self.assertEqual(v["verdict"], "VALIDATED")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(len(v["checks"]), 36)

    def test_computed_outputs(self):
        """Compute v = evaluate(copy.deepcopy(VALIDATED)); assert v['results_sets_reported'] == 3; assert
        v['params_to_data_ratio'] == '0.0050'; assert v['paper_gate_status'] == 'completed'; assert
        v['over_500_trade_declared'] is True."""
        v = evaluate(copy.deepcopy(VALIDATED))
        self.assertEqual(v["results_sets_reported"], 3)
        self.assertEqual(v["params_to_data_ratio"], "0.0050")
        self.assertEqual(v["paper_gate_status"], "completed")
        self.assertIs(v["over_500_trade_declared"], True)

    def test_look_ahead_fails_harness_red_line(self):
        """Work from a deep copy of VALIDATED as m; set m['harness']['look_ahead_used'] to True; compute v
        = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert v['sections']['harness_standards']
        == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["harness"]["look_ahead_used"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["harness_standards"], "fail")

    def test_unrealistic_fills_fail(self):
        """Work from a deep copy of VALIDATED as m; set m['harness']['realistic_fills_modeled'] to False;
        assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["harness"]["realistic_fills_modeled"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_oos_not_reported_fails_protocol(self):
        """Work from a deep copy of VALIDATED as m; set m['protocol']['out_of_sample_reported'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert
        v['sections']['protocol_and_reporting'] == 'fail'; assert v['results_sets_reported'] == 2."""
        m = copy.deepcopy(VALIDATED)
        m["protocol"]["out_of_sample_reported"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["protocol_and_reporting"], "fail")
        self.assertEqual(v["results_sets_reported"], 2)

    def test_holdout_touched_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['protocol']['holdout_untouched_until_end'] to
        False; assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["protocol"]["holdout_untouched_until_end"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_not_reported_side_by_side_fails_quality_gate(self):
        """Work from a deep copy of VALIDATED as m; set m['protocol']['reported_side_by_side'] to False;
        assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["protocol"]["reported_side_by_side"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_unmodeled_commissions_fail_costs(self):
        """Work from a deep copy of VALIDATED as m; set m['costs']['commissions_modeled'] to False; compute
        v = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert
        v['sections']['costs_and_frictions'] == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["costs"]["commissions_modeled"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["costs_and_frictions"], "fail")

    def test_skipped_costs_fail_red_line(self):
        """Work from a deep copy of VALIDATED as m; set m['costs']['costs_skipped'] to True; compute v =
        evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert v['sections']['costs_and_frictions']
        == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["costs"]["costs_skipped"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["costs_and_frictions"], "fail")

    def test_taxes_material_but_not_modeled_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['costs']['taxes_modeled'] to False; assert
        evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["costs"]["taxes_modeled"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_taxes_not_material_passes_without_modeling(self):
        """Work from a deep copy of VALIDATED as m; set m['costs']['taxes_material'] to False; remove
        m['costs']['taxes_modeled']; assert evaluate(m)['verdict'] == 'VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["costs"]["taxes_material"] = False
        del m["costs"]["taxes_modeled"]
        self.assertEqual(evaluate(m)["verdict"], "VALIDATED")

    def test_taxes_material_evidence_absent_is_insufficient(self):
        """Work from a deep copy of VALIDATED as m; remove m['costs']['taxes_modeled']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['sections']['costs_and_frictions'] == 'insufficient_evidence'."""
        m = copy.deepcopy(VALIDATED)
        del m["costs"]["taxes_modeled"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["costs_and_frictions"],
                         "insufficient_evidence")

    def test_curve_fit_parameters_fail_red_line(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['curve_fit_parameters_used'] to True;
        compute v = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert
        v['sections']['overfit_and_fragility'] == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["curve_fit_parameters_used"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["overfit_and_fragility"], "fail")

    def test_sharp_peak_sensitivity_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['sensitivity_shows_smooth_plateau'] to
        False; assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["sensitivity_shows_smooth_plateau"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_ratio_recomputed_with_no_acceptance_bar(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['parameter_count'] to 900; compute v =
        evaluate(m); assert v['verdict'] == 'VALIDATED'; assert v['params_to_data_ratio'] == '0.7500'."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["parameter_count"] = 900
        v = evaluate(m)
        # A high ratio is reported, never failed: the skill states
        # no numeric bar.
        self.assertEqual(v["verdict"], "VALIDATED")
        self.assertEqual(v["params_to_data_ratio"], "0.7500")

    def test_ratio_zero_observations_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['observation_count'] to 0; compute v =
        evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert v['params_to_data_ratio'] is None."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["observation_count"] = 0
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertIsNone(v["params_to_data_ratio"])

    def test_ratio_counts_absent_is_insufficient(self):
        """Work from a deep copy of VALIDATED as m; remove m['overfit']['parameter_count']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['params_to_data_ratio'] is
        None."""
        m = copy.deepcopy(VALIDATED)
        del m["overfit"]["parameter_count"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(v["params_to_data_ratio"])

    def test_regime_dependence_not_checked_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['fragility']['regime_dependence_checked'] to
        False; assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["fragility"]["regime_dependence_checked"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_paper_gate_not_completed_or_waived_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['paper']['completed'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert v['sections']['paper_gate'] ==
        'fail'; assert v['paper_gate_status'] == 'not_completed'."""
        m = copy.deepcopy(VALIDATED)
        m["paper"]["completed"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["paper_gate"], "fail")
        self.assertEqual(v["paper_gate_status"], "not_completed")

    def test_paper_waiver_with_reason_and_approval_validates(self):
        """Work from a deep copy of VALIDATED as m; set m['paper'] to a dict with keys
        period_or_fill_count_defined, completed, waived, waiver_written_reason,
        waiver_approval_recorded; compute v = evaluate(m); assert v['verdict'] == 'VALIDATED'; assert
        v['paper_gate_status'] == 'waived'."""
        m = copy.deepcopy(VALIDATED)
        m["paper"] = {"period_or_fill_count_defined": True,
                      "completed": False,
                      "waived": True,
                      "waiver_written_reason": True,
                      "waiver_approval_recorded": True}
        v = evaluate(m)
        self.assertEqual(v["verdict"], "VALIDATED")
        self.assertEqual(v["paper_gate_status"], "waived")

    def test_paper_waiver_without_reason_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['paper'] to a dict with keys
        period_or_fill_count_defined, completed, waived, waiver_written_reason,
        waiver_approval_recorded; compute v = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED';
        assert v['sections']['paper_gate'] == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["paper"] = {"period_or_fill_count_defined": True,
                      "completed": False,
                      "waived": True,
                      "waiver_written_reason": False,
                      "waiver_approval_recorded": True}
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(v["sections"]["paper_gate"], "fail")

    def test_paper_waiver_reason_absent_is_insufficient(self):
        """Work from a deep copy of VALIDATED as m; set m['paper'] to a dict with keys
        period_or_fill_count_defined, completed, waived, waiver_approval_recorded; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'."""
        m = copy.deepcopy(VALIDATED)
        m["paper"] = {"period_or_fill_count_defined": True,
                      "completed": False,
                      "waived": True,
                      "waiver_approval_recorded": True}
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_live_vs_model_not_compared_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['paper']['live_vs_model_compared'] to False;
        assert evaluate(m)['verdict'] == 'NOT_VALIDATED'."""
        m = copy.deepcopy(VALIDATED)
        m["paper"]["live_vs_model_compared"] = False
        self.assertEqual(evaluate(m)["verdict"], "NOT_VALIDATED")

    def test_kill_criteria_not_defined_fails(self):
        """Work from a deep copy of VALIDATED as m; set
        m['monitoring']['kill_criteria_defined_before_scaling'] to False; compute v = evaluate(m);
        assert v['verdict'] == 'NOT_VALIDATED'; assert v['sections']['live_monitoring_and_house_gates']
        == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["monitoring"]["kill_criteria_defined_before_scaling"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(
            v["sections"]["live_monitoring_and_house_gates"], "fail")

    def test_trade_over_500_without_clear_yes_fails(self):
        """Work from a deep copy of VALIDATED as m; set m['house_gates']['clear_yes_for_trades_over_500']
        to False; compute v = evaluate(m); assert v['verdict'] == 'NOT_VALIDATED'; assert
        v['over_500_trade_declared'] is True."""
        m = copy.deepcopy(VALIDATED)
        m["house_gates"]["clear_yes_for_trades_over_500"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertIs(v["over_500_trade_declared"], True)

    def test_trade_at_exactly_500_does_not_bind_clear_yes(self):
        """Work from a deep copy of VALIDATED as m; set m['house_gates']['max_planned_trade_usd'] to 500;
        remove m['house_gates']['clear_yes_for_trades_over_500']; compute v = evaluate(m); assert
        v['verdict'] == 'VALIDATED'; assert v['over_500_trade_declared'] is False."""
        m = copy.deepcopy(VALIDATED)
        m["house_gates"]["max_planned_trade_usd"] = 500
        del m["house_gates"]["clear_yes_for_trades_over_500"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "VALIDATED")
        self.assertIs(v["over_500_trade_declared"], False)

    def test_trade_over_500_clear_yes_absent_is_insufficient(self):
        """Work from a deep copy of VALIDATED as m; remove
        m['house_gates']['clear_yes_for_trades_over_500']; compute v = evaluate(m); assert v['verdict']
        == 'INSUFFICIENT_EVIDENCE'; assert v['over_500_trade_declared'] is True."""
        m = copy.deepcopy(VALIDATED)
        del m["house_gates"]["clear_yes_for_trades_over_500"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIs(v["over_500_trade_declared"], True)

    def test_backtest_alone_as_confirmation_fails_red_line(self):
        """Work from a deep copy of VALIDATED as m; set
        m['house_gates']['backtest_used_as_sole_live_confirmation'] to True; compute v = evaluate(m);
        assert v['verdict'] == 'NOT_VALIDATED'; assert v['sections']['live_monitoring_and_house_gates']
        == 'fail'."""
        m = copy.deepcopy(VALIDATED)
        m["house_gates"]["backtest_used_as_sole_live_confirmation"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "NOT_VALIDATED")
        self.assertEqual(
            v["sections"]["live_monitoring_and_house_gates"], "fail")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of VALIDATED as m; remove m['costs']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['costs_and_frictions'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(VALIDATED)
        del m["costs"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["costs_and_frictions"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['results_sets_reported'] == 0; assert v['params_to_data_ratio'] is None; assert
        v['paper_gate_status'] is None; assert v['over_500_trade_declared'] is None."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["results_sets_reported"], 0)
        self.assertIsNone(v["params_to_data_ratio"])
        self.assertIsNone(v["paper_gate_status"])
        self.assertIsNone(v["over_500_trade_declared"])

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(VALIDATED)); assert 'VERDICT: VALIDATED' in stamp(v)."""
        v = evaluate(copy.deepcopy(VALIDATED))
        self.assertIn("VERDICT: VALIDATED", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    """F1 regression (external verification Wave 1): a documented
    field present with the wrong JSON type is rejected with
    ValueError naming the field — never evaluated into a verdict.
    The first case mirrors the recorded external malformed input."""

    def test_recorded_malformed_case_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'strategy': 'Malformed-Input', 'harness':
        'should_be_an_object'}); assert 'harness' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"strategy": "Malformed-Input",
                      "harness": "should_be_an_object"})
        self.assertIn("harness", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'harness': 'should_be_an_object'}); assert
        'harness' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"harness": "should_be_an_object"})
        self.assertIn("harness", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of VALIDATED as m; set m['harness']['deterministic_runs'] to 'yes'; expect
        ValueError to be raised by: call evaluate(m); assert 'harness.deterministic_runs' in
        str(ctx.exception)."""
        m = copy.deepcopy(VALIDATED)
        m["harness"]["deterministic_runs"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("harness.deterministic_runs", str(ctx.exception))

    def test_parameter_count_as_string_rejected(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['parameter_count'] to 'six'; expect
        ValueError to be raised by: call evaluate(m); assert 'overfit.parameter_count' in
        str(ctx.exception)."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["parameter_count"] = "six"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("overfit.parameter_count", str(ctx.exception))

    def test_observation_count_as_string_rejected(self):
        """Work from a deep copy of VALIDATED as m; set m['overfit']['observation_count'] to 'many'; expect
        ValueError to be raised by: call evaluate(m); assert 'overfit.observation_count' in
        str(ctx.exception)."""
        m = copy.deepcopy(VALIDATED)
        m["overfit"]["observation_count"] = "many"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("overfit.observation_count", str(ctx.exception))

    def test_max_planned_trade_as_string_rejected(self):
        """Work from a deep copy of VALIDATED as m; set m['house_gates']['max_planned_trade_usd'] to
        '1500'; expect ValueError to be raised by: call evaluate(m); assert
        'house_gates.max_planned_trade_usd' in str(ctx.exception)."""
        m = copy.deepcopy(VALIDATED)
        m["house_gates"]["max_planned_trade_usd"] = "1500"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("house_gates.max_planned_trade_usd",
                      str(ctx.exception))

    def test_null_field_rejected(self):
        """Work from a deep copy of VALIDATED as m; set m['costs'] to None; expect ValueError to be raised
        by: call evaluate(m); assert 'costs' in str(ctx.exception)."""
        m = copy.deepcopy(VALIDATED)
        m["costs"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("costs", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
