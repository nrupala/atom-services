import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from buyer_test_card import evaluate, stamp  # noqa: E402

COMPLETE = {
    "idea": "A two-week POC of a new search backend for the house stack",
    "decision": "adopt",
    "disposition": "disposable",
    "hypothesis": {"written": True,
                   "single": True,
                   "states_capability_under_constraints": True},
    "criteria": {"success_written_before_start": True,
                 "kill_written_before_start": True,
                 "agreed_by_decision_owner_before_build": True},
    "timebox": {"hard_limit_set": True,
                "limit_days": 10,
                "elapsed_days": 8,
                "scope_limited_to_critical_path": True,
                "scope_creep_refused_politely": True},
    "evidence": {"from_measurements_tests_or_demo": True,
                 "numbers_over_impressions": True,
                 "stubs_and_mocks_recorded": True},
    "production_boundary": {"slid_into_production": False,
                            "claimed_as_production_evidence": False},
    "findings": {"memo_written": True,
                 "rationale_references_criteria": True,
                 "decision_logged": True,
                 "not_tested_list_clear": True,
                 "adopting_routed_through_full_team_process": True},
}


def check_status(v, name):
    """Return the result of next((c['status'] for c in v['checks'] if c['check'] == name))."""
    return next(c["status"] for c in v["checks"] if c["check"] == name)


class VerdictTests(unittest.TestCase):
    def test_complete_manifest_is_card_complete(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert v['verdict'] == 'CARD_COMPLETE'; assert
        all((s == 'pass' for s in v['sections'].values())) is truthy; assert v['computed_status'] ==
        'within_stated_limits_on_declared_evidence'; assert len(v['checks']) == 22; assert
        v['timebox_limit_days'] == 10; assert v['timebox_elapsed_days'] == 8; assert
        v['timebox_overrun_days'] == '-2.000000'; assert v['decision'] == 'adopt'; assert
        v['disposition'] == 'disposable'."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertEqual(v["verdict"], "CARD_COMPLETE")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(v["computed_status"],
                         "within_stated_limits_on_declared_evidence")
        self.assertEqual(len(v["checks"]), 22)
        self.assertEqual(v["timebox_limit_days"], 10)
        self.assertEqual(v["timebox_elapsed_days"], 8)
        self.assertEqual(v["timebox_overrun_days"], "-2.000000")
        self.assertEqual(v["decision"], "adopt")
        self.assertEqual(v["disposition"], "disposable")

    def test_elapsed_exactly_at_limit_passes(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['elapsed_days'] to 10; compute v =
        evaluate(m); assert v['verdict'] == 'CARD_COMPLETE'; assert v['timebox_overrun_days'] ==
        '0.000000'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["elapsed_days"] = 10
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_COMPLETE")
        self.assertEqual(v["timebox_overrun_days"], "0.000000")

    def test_elapsed_above_limit_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['elapsed_days'] to 13; compute v =
        evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert
        v['sections']['timebox_and_scope'] == 'fail'; assert check_status(v,
        'timebox_within_declared_limit') == 'fail'; assert v['timebox_overrun_days'] == '3.000000';
        assert v['computed_status'] == 'outside_stated_limits_on_declared_evidence'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["elapsed_days"] = 13
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(v["sections"]["timebox_and_scope"], "fail")
        self.assertEqual(
            check_status(v, "timebox_within_declared_limit"), "fail")
        self.assertEqual(v["timebox_overrun_days"], "3.000000")
        self.assertEqual(v["computed_status"],
                         "outside_stated_limits_on_declared_evidence")

    def test_zero_timebox_limit_fails_unbounded(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['limit_days'] to 0; set
        m['timebox']['elapsed_days'] to 0; compute v = evaluate(m); assert v['verdict'] ==
        'CARD_NOT_COMPLETE'; assert check_status(v, 'timebox_within_declared_limit') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["limit_days"] = 0
        m["timebox"]["elapsed_days"] = 0
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "timebox_within_declared_limit"), "fail")

    def test_negative_elapsed_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['elapsed_days'] to -1; assert
        evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["elapsed_days"] = -1
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_fractional_days_within_limit_pass(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['limit_days'] to 2.5; set
        m['timebox']['elapsed_days'] to 2.25; compute v = evaluate(m); assert v['verdict'] ==
        'CARD_COMPLETE'; assert v['timebox_overrun_days'] == '-0.250000'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["limit_days"] = 2.5
        m["timebox"]["elapsed_days"] = 2.25
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_COMPLETE")
        self.assertEqual(v["timebox_overrun_days"], "-0.250000")

    def test_missing_timebox_numbers_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['timebox']['elapsed_days']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'timebox_within_declared_limit') == 'missing'; assert v['computed_status'] is None; assert
        v['timebox_limit_days'] == 10; assert v['timebox_elapsed_days'] is None; assert
        v['timebox_overrun_days'] is None."""
        m = copy.deepcopy(COMPLETE)
        del m["timebox"]["elapsed_days"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "timebox_within_declared_limit"), "missing")
        self.assertIsNone(v["computed_status"])
        self.assertEqual(v["timebox_limit_days"], 10)
        self.assertIsNone(v["timebox_elapsed_days"])
        self.assertIsNone(v["timebox_overrun_days"])

    def test_long_timebox_not_capped_by_invented_threshold(self):
        # The skill states no numeric cap ("days, not weeks" states
        # no number); a 60-day declared limit honoured by the
        # elapsed time passes the computed check on its own terms.
        """Work from a deep copy of COMPLETE as m; set m['timebox']['limit_days'] to 60; set
        m['timebox']['elapsed_days'] to 45; assert evaluate(m)['verdict'] == 'CARD_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["limit_days"] = 60
        m["timebox"]["elapsed_days"] = 45
        self.assertEqual(evaluate(m)["verdict"], "CARD_COMPLETE")

    def test_each_stated_decision_passes(self):
        """For each decision in ('adopt', 'adapt', 'abandon'): work from a deep copy of COMPLETE as m; set
        m['decision'] to decision; assert evaluate(m)['verdict'] == 'CARD_COMPLETE'."""
        for decision in ("adopt", "adapt", "abandon"):
            m = copy.deepcopy(COMPLETE)
            m["decision"] = decision
            self.assertEqual(evaluate(m)["verdict"], "CARD_COMPLETE")

    def test_unstated_decision_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['decision'] to 'ship_it'; compute v = evaluate(m);
        assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert check_status(v,
        'decision_is_a_stated_option') == 'fail'; assert v['computed_status'] ==
        'outside_stated_limits_on_declared_evidence'."""
        m = copy.deepcopy(COMPLETE)
        m["decision"] = "ship_it"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "decision_is_a_stated_option"), "fail")
        self.assertEqual(v["computed_status"],
                         "outside_stated_limits_on_declared_evidence")

    def test_missing_decision_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['decision']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v, 'decision_is_a_stated_option')
        == 'missing'."""
        m = copy.deepcopy(COMPLETE)
        del m["decision"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "decision_is_a_stated_option"), "missing")

    def test_each_stated_disposition_passes(self):
        """For each disposition in ('disposable', 'slated_for_hardening'): work from a deep copy of
        COMPLETE as m; set m['disposition'] to disposition; assert evaluate(m)['verdict'] ==
        'CARD_COMPLETE'."""
        for disposition in ("disposable", "slated_for_hardening"):
            m = copy.deepcopy(COMPLETE)
            m["disposition"] = disposition
            self.assertEqual(evaluate(m)["verdict"], "CARD_COMPLETE")

    def test_unstated_disposition_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['disposition'] to 'production'; compute v =
        evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert check_status(v,
        'disposition_is_a_stated_option') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["disposition"] = "production"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(
            check_status(v, "disposition_is_a_stated_option"), "fail")

    def test_missing_disposition_is_missing(self):
        """Work from a deep copy of COMPLETE as m; remove m['disposition']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'disposition_is_a_stated_option') == 'missing'."""
        m = copy.deepcopy(COMPLETE)
        del m["disposition"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "disposition_is_a_stated_option"),
            "missing")

    def test_hypothesis_not_written_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['hypothesis']['written'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert v['sections']['hypothesis'] ==
        'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["hypothesis"]["written"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(v["sections"]["hypothesis"], "fail")

    def test_multiple_hypotheses_fail(self):
        """Work from a deep copy of COMPLETE as m; set m['hypothesis']['single'] to False; assert
        evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["hypothesis"]["single"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_kill_criteria_not_written_before_start_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['criteria']['kill_written_before_start'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert
        v['sections']['criteria_upfront'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["criteria"]["kill_written_before_start"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(v["sections"]["criteria_upfront"], "fail")

    def test_criteria_not_agreed_by_owner_fails(self):
        """Work from a deep copy of COMPLETE as m; set
        m['criteria']['agreed_by_decision_owner_before_build'] to False; assert evaluate(m)['verdict']
        == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["criteria"]["agreed_by_decision_owner_before_build"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_scope_creep_not_refused_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['scope_creep_refused_politely'] to
        False; assert evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["scope_creep_refused_politely"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_slid_into_production_fails_red_line(self):
        """Work from a deep copy of COMPLETE as m; set m['production_boundary']['slid_into_production'] to
        True; compute v = evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert
        v['sections']['disposition_and_production_boundary'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["production_boundary"]["slid_into_production"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(
            v["sections"]["disposition_and_production_boundary"],
            "fail")

    def test_claimed_as_production_evidence_fails_red_line(self):
        """Work from a deep copy of COMPLETE as m; set
        m['production_boundary']['claimed_as_production_evidence'] to True; assert
        evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["production_boundary"]["claimed_as_production_evidence"] = True
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_stubs_not_recorded_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['evidence']['stubs_and_mocks_recorded'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'CARD_NOT_COMPLETE'; assert
        v['sections']['evidence'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["evidence"]["stubs_and_mocks_recorded"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "CARD_NOT_COMPLETE")
        self.assertEqual(v["sections"]["evidence"], "fail")

    def test_rationale_not_referencing_criteria_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['findings']['rationale_references_criteria'] to
        False; assert evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["findings"]["rationale_references_criteria"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_not_tested_list_not_clear_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['findings']['not_tested_list_clear'] to False;
        assert evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["findings"]["not_tested_list_clear"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_adopting_not_routed_through_full_process_fails(self):
        """Work from a deep copy of COMPLETE as m; set
        m['findings']['adopting_routed_through_full_team_process'] to False; assert
        evaluate(m)['verdict'] == 'CARD_NOT_COMPLETE'."""
        m = copy.deepcopy(COMPLETE)
        m["findings"]["adopting_routed_through_full_team_process"] = False
        self.assertEqual(evaluate(m)["verdict"], "CARD_NOT_COMPLETE")

    def test_absent_section_is_insufficient_not_failed(self):
        """Work from a deep copy of COMPLETE as m; remove m['evidence']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['evidence'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(COMPLETE)
        del m["evidence"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["evidence"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['computed_status'] is None; assert v['timebox_limit_days'] is None; assert
        v['timebox_elapsed_days'] is None; assert v['timebox_overrun_days'] is None; assert
        v['decision'] is None; assert v['disposition'] is None."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(v["computed_status"])
        self.assertIsNone(v["timebox_limit_days"])
        self.assertIsNone(v["timebox_elapsed_days"])
        self.assertIsNone(v["timebox_overrun_days"])
        self.assertIsNone(v["decision"])
        self.assertIsNone(v["disposition"])

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert 'VERDICT: CARD_COMPLETE' in stamp(v)."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertIn("VERDICT: CARD_COMPLETE", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    """F1 regression (external verification Wave 1): a documented
    field present with the wrong JSON type is rejected with
    ValueError naming the field — never evaluated into a verdict."""

    def test_top_level_string_field_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['idea'] to 12345; expect ValueError to be raised
        by: call evaluate(m); assert 'idea' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["idea"] = 12345
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("idea", str(ctx.exception))

    def test_vocabulary_string_field_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['decision'] to 42; expect ValueError to be raised
        by: call evaluate(m); assert 'decision' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["decision"] = 42
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("decision", str(ctx.exception))

    def test_vocabulary_string_field_as_boolean_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['disposition'] to True; expect ValueError to be
        raised by: call evaluate(m); assert 'disposition' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["disposition"] = True
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("disposition", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'hypothesis': 'should-be-an-object'}); assert
        'hypothesis' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"hypothesis": "should-be-an-object"})
        self.assertIn("hypothesis", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['hypothesis']['written'] to 'yes'; expect
        ValueError to be raised by: call evaluate(m); assert 'hypothesis.written' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["hypothesis"]["written"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("hypothesis.written", str(ctx.exception))

    def test_boolean_leaf_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['production_boundary']['slid_into_production'] to
        1; expect ValueError to be raised by: call evaluate(m); assert
        'production_boundary.slid_into_production' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["production_boundary"]["slid_into_production"] = 1
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("production_boundary.slid_into_production",
                      str(ctx.exception))

    def test_numeric_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['limit_days'] to '10 days'; expect
        ValueError to be raised by: call evaluate(m); assert 'timebox.limit_days' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["limit_days"] = "10 days"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("timebox.limit_days", str(ctx.exception))

    def test_numeric_leaf_as_boolean_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['timebox']['elapsed_days'] to True; expect
        ValueError to be raised by: call evaluate(m); assert 'timebox.elapsed_days' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["timebox"]["elapsed_days"] = True
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("timebox.elapsed_days", str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['criteria'] to None; expect ValueError to be
        raised by: call evaluate(m); assert 'criteria' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["criteria"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("criteria", str(ctx.exception))

    def test_null_leaf_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['findings']['decision_logged'] to None; expect
        ValueError to be raised by: call evaluate(m); assert 'findings.decision_logged' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["findings"]["decision_logged"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("findings.decision_logged", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
