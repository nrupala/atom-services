import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from data_analysis_deliverable import evaluate, stamp  # noqa: E402

COMPLETE = {
    "question": "Should we expand the onboarding experiment?",
    "framing": {"question_stated": True,
                "decision_named": True,
                "decision_owner_named": True,
                "decision_deadline_stated": True,
                "data_that_would_change_decision_stated": True},
    "data": {"sources": ["product_events", "billing_ledger"],
             "provenance_documented": True,
             "coverage_documented": True,
             "definitions_documented": True,
             "metrics_have_single_definition": True,
             "gaps_documented": True,
             "biases_documented": True},
    "analysis": {"distributions_shown": True,
                 "segments_shown": True,
                 "trends_on_comparable_windows": True,
                 "cherry_picked_baselines_used": False,
                 "decomposition_performed": True,
                 "cohort_views_shown": True,
                 "mechanisms_triangulated": True},
    "figures": {"values": [10, 20, 30, 40],
                "stated_total": 100,
                "stated_mean": 25,
                "prior_window_value": 80,
                "current_window_value": 100,
                "stated_percent_change": 25},
    "inference": {"sample_size_or_power_considered": True,
                  "uncertainty_stated": True,
                  "practical_vs_statistical_significance_distinguished": True,
                  "multiple_comparisons_checked": True,
                  "causal_claims_from_observational_data_alone": False},
    "recommendation": {"so_what_stated": True,
                       "recommendation_made": True,
                       "expected_effect_stated": True,
                       "recommendation_owner_named": True,
                       "measurement_plan_stated": True,
                       "uncertainty_stated_plainly": True},
    "report": {"covers_question_data_method_finding_recommendation_caveats": True,
               "is_one_page": True,
               "caveats_stated": True,
               "charts_oversell_findings": False,
               "numbers_reproducible": True},
    "closure": {"predicted_vs_actual_compared": True,
                "model_of_world_updated": True},
}


def check_status(v, name):
    """Return the result of next((c['status'] for c in v['checks'] if c['check'] == name))."""
    return next(c["status"] for c in v["checks"] if c["check"] == name)


class VerdictTests(unittest.TestCase):
    def test_complete_manifest_is_deliverable_complete(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert v['verdict'] == 'DELIVERABLE_COMPLETE';
        assert all((s == 'pass' for s in v['sections'].values())) is truthy; assert v['computed_status']
        == 'within_stated_limits_on_declared_evidence'; assert len(v['checks']) == 40; assert
        v['recomputed_total'] == '100.000000'; assert v['recomputed_mean'] == '25.000000'; assert
        v['recomputed_percent_change'] == '25.000000'."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertEqual(v["verdict"], "DELIVERABLE_COMPLETE")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(v["computed_status"],
                         "within_stated_limits_on_declared_evidence")
        self.assertEqual(len(v["checks"]), 40)
        self.assertEqual(v["recomputed_total"], "100.000000")
        self.assertEqual(v["recomputed_mean"], "25.000000")
        self.assertEqual(v["recomputed_percent_change"], "25.000000")

    def test_figures_at_other_values_pass(self):
        """Work from a deep copy of COMPLETE as m; set m['figures'] to a dict with keys values,
        stated_total, stated_mean, prior_window_value, current_window_value, stated_percent_change;
        compute v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_COMPLETE'; assert
        v['recomputed_percent_change'] == '-20.000000'."""
        m = copy.deepcopy(COMPLETE)
        m["figures"] = {"values": [5, 15],
                        "stated_total": 20,
                        "stated_mean": 10,
                        "prior_window_value": 50,
                        "current_window_value": 40,
                        "stated_percent_change": -20}
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_COMPLETE")
        self.assertEqual(v["recomputed_percent_change"], "-20.000000")

    def test_stated_total_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['stated_total'] to 101; compute v =
        evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        v['sections']['descriptive_and_diagnostic'] == 'fail'; assert check_status(v,
        'stated_total_matches_declared_values') == 'fail'; assert v['computed_status'] ==
        'outside_stated_limits_on_declared_evidence'."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["stated_total"] = 101
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(v["sections"]["descriptive_and_diagnostic"], "fail")
        self.assertEqual(
            check_status(v, "stated_total_matches_declared_values"), "fail")
        self.assertEqual(v["computed_status"],
                         "outside_stated_limits_on_declared_evidence")

    def test_stated_mean_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['stated_mean'] to 26; compute v =
        evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert check_status(v,
        'stated_mean_matches_declared_values') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["stated_mean"] = 26
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "stated_mean_matches_declared_values"), "fail")

    def test_stated_percent_change_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['stated_percent_change'] to 20; compute
        v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert check_status(v,
        'stated_percent_change_matches_declared_windows') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["stated_percent_change"] = 20
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            check_status(
                v, "stated_percent_change_matches_declared_windows"),
            "fail")

    def test_zero_prior_window_fails_percent_change(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['prior_window_value'] to 0; set
        m['figures']['stated_percent_change'] to 0; compute v = evaluate(m); assert v['verdict'] ==
        'DELIVERABLE_NOT_COMPLETE'; assert v['recomputed_percent_change'] is None."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["prior_window_value"] = 0
        m["figures"]["stated_percent_change"] = 0
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertIsNone(v["recomputed_percent_change"])

    def test_empty_values_list_fails_computed(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['values'] to []; compute v =
        evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert check_status(v,
        'stated_total_matches_declared_values') == 'fail'; assert v['recomputed_total'] is None; assert
        v['recomputed_mean'] is None."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["values"] = []
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "stated_total_matches_declared_values"), "fail")
        self.assertIsNone(v["recomputed_total"])
        self.assertIsNone(v["recomputed_mean"])

    def test_missing_figure_inputs_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['figures']['stated_mean']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'stated_mean_matches_declared_values') == 'missing'; assert v['computed_status'] is None; assert
        v['recomputed_mean'] == '25.000000'."""
        m = copy.deepcopy(COMPLETE)
        del m["figures"]["stated_mean"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "stated_mean_matches_declared_values"),
            "missing")
        self.assertIsNone(v["computed_status"])
        self.assertEqual(v["recomputed_mean"], "25.000000")

    def test_missing_values_list_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['figures']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['recomputed_total'] is None; assert
        v['recomputed_percent_change'] is None."""
        m = copy.deepcopy(COMPLETE)
        del m["figures"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(v["recomputed_total"])
        self.assertIsNone(v["recomputed_percent_change"])

    def test_question_not_stated_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['framing']['question_stated'] to False; compute v
        = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        v['sections']['question_framing'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["framing"]["question_stated"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(v["sections"]["question_framing"], "fail")

    def test_decision_owner_not_named_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['framing']['decision_owner_named'] to False;
        assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["framing"]["decision_owner_named"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_no_data_sources_declared_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['data']['sources'] to []; compute v = evaluate(m);
        assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert check_status(v,
        'data_sources_declared') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["data"]["sources"] = []
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "data_sources_declared"), "fail")

    def test_missing_data_sources_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['data']['sources']; compute v = evaluate(m);
        assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v, 'data_sources_declared')
        == 'missing'."""
        m = copy.deepcopy(COMPLETE)
        del m["data"]["sources"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "data_sources_declared"), "missing")

    def test_provenance_not_documented_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['data']['provenance_documented'] to False; compute
        v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        v['sections']['data_provenance'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["data"]["provenance_documented"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(v["sections"]["data_provenance"], "fail")

    def test_metric_with_two_definitions_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['data']['metrics_have_single_definition'] to
        False; assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["data"]["metrics_have_single_definition"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_cherry_picked_baselines_fail(self):
        """Work from a deep copy of COMPLETE as m; set m['analysis']['cherry_picked_baselines_used'] to
        True; compute v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        check_status(v, 'no_cherry_picked_baselines') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["analysis"]["cherry_picked_baselines_used"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "no_cherry_picked_baselines"), "fail")

    def test_distributions_not_shown_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['analysis']['distributions_shown'] to False;
        assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["analysis"]["distributions_shown"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_causal_claims_from_observational_alone_fail_red_line(self):
        """Work from a deep copy of COMPLETE as m; set
        m['inference']['causal_claims_from_observational_data_alone'] to True; compute v = evaluate(m);
        assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert v['sections']['statistical_care'] ==
        'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["inference"]["causal_claims_from_observational_data_alone"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(v["sections"]["statistical_care"], "fail")

    def test_multiple_comparisons_not_checked_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['inference']['multiple_comparisons_checked'] to
        False; assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["inference"]["multiple_comparisons_checked"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_uncertainty_not_stated_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['inference']['uncertainty_stated'] to False;
        assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["inference"]["uncertainty_stated"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_recommendation_without_owner_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['recommendation']['recommendation_owner_named'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        v['sections']['insight_and_action'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["recommendation"]["recommendation_owner_named"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(v["sections"]["insight_and_action"], "fail")

    def test_recommendation_without_measurement_plan_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['recommendation']['measurement_plan_stated'] to
        False; assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["recommendation"]["measurement_plan_stated"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_charts_that_oversell_fail_red_line(self):
        """Work from a deep copy of COMPLETE as m; set m['report']['charts_oversell_findings'] to True;
        compute v = evaluate(m); assert v['verdict'] == 'DELIVERABLE_NOT_COMPLETE'; assert
        v['sections']['reporting_and_reproducibility'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["report"]["charts_oversell_findings"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "DELIVERABLE_NOT_COMPLETE")
        self.assertEqual(
            v["sections"]["reporting_and_reproducibility"], "fail")

    def test_caveats_not_stated_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['report']['caveats_stated'] to False; assert
        evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["report"]["caveats_stated"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_numbers_not_reproducible_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['report']['numbers_reproducible'] to False; assert
        evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["report"]["numbers_reproducible"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_loop_not_closed_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['closure']['predicted_vs_actual_compared'] to
        False; assert evaluate(m)['verdict'] == 'DELIVERABLE_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["closure"]["predicted_vs_actual_compared"] = False
        self.assertEqual(evaluate(m)["verdict"], "DELIVERABLE_NOT_COMPLETE")

    def test_absent_section_is_insufficient_not_failed(self):
        """Work from a deep copy of COMPLETE as m; remove m['inference']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['statistical_care'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(COMPLETE)
        del m["inference"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["statistical_care"],
                         "insufficient_evidence")

    def test_sparse_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({'question': 'Why did churn rise?'}); assert v['verdict'] ==
        'INSUFFICIENT_EVIDENCE'; assert v['computed_status'] is None."""
        v = evaluate({"question": "Why did churn rise?"})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(v["computed_status"])

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['computed_status'] is None; assert v['recomputed_total'] is None; assert v['recomputed_mean']
        is None; assert v['recomputed_percent_change'] is None; assert v['question'] is None."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(v["computed_status"])
        self.assertIsNone(v["recomputed_total"])
        self.assertIsNone(v["recomputed_mean"])
        self.assertIsNone(v["recomputed_percent_change"])
        self.assertIsNone(v["question"])

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert 'VERDICT: DELIVERABLE_COMPLETE' in
        stamp(v)."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertIn("VERDICT: DELIVERABLE_COMPLETE", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    """F1 regression: a documented field present with the wrong
    JSON type is rejected with ValueError naming the field."""

    def test_top_level_string_field_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['question'] to 12345; expect ValueError to be
        raised by: call evaluate(m); assert 'question' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["question"] = 12345
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("question", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'framing': 'should-be-an-object'}); assert
        'framing' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"framing": "should-be-an-object"})
        self.assertIn("framing", str(ctx.exception))

    def test_list_field_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['data']['sources'] to 'product_events'; expect
        ValueError to be raised by: call evaluate(m); assert 'data.sources' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["data"]["sources"] = "product_events"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("data.sources", str(ctx.exception))

    def test_list_entry_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['data']['sources'] to ['product_events', 42];
        expect ValueError to be raised by: call evaluate(m); assert 'data.sources[1]' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["data"]["sources"] = ["product_events", 42]
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("data.sources[1]", str(ctx.exception))

    def test_numeric_list_entry_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['values'] to [10, '20']; expect
        ValueError to be raised by: call evaluate(m); assert 'figures.values[1]' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["values"] = [10, "20"]
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("figures.values[1]", str(ctx.exception))

    def test_numeric_list_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['values'] to '10,20,30,40'; expect
        ValueError to be raised by: call evaluate(m); assert 'figures.values' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["values"] = "10,20,30,40"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("figures.values", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['framing']['question_stated'] to 'yes'; expect
        ValueError to be raised by: call evaluate(m); assert 'framing.question_stated' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["framing"]["question_stated"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("framing.question_stated", str(ctx.exception))

    def test_numeric_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['stated_total'] to '100'; expect
        ValueError to be raised by: call evaluate(m); assert 'figures.stated_total' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["stated_total"] = "100"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("figures.stated_total", str(ctx.exception))

    def test_numeric_leaf_as_boolean_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['figures']['stated_mean'] to True; expect
        ValueError to be raised by: call evaluate(m); assert 'figures.stated_mean' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["figures"]["stated_mean"] = True
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("figures.stated_mean", str(ctx.exception))

    def test_nested_boolean_leaf_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['closure']['model_of_world_updated'] to 1; expect
        ValueError to be raised by: call evaluate(m); assert 'closure.model_of_world_updated' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["closure"]["model_of_world_updated"] = 1
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("closure.model_of_world_updated",
                      str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['figures'] to None; expect ValueError to be raised
        by: call evaluate(m); assert 'figures' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["figures"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("figures", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
