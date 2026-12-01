import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from decision_trap_sweep import evaluate, stamp  # noqa: E402

CLEAR = {
    "decision": "adopt the new routing vendor",
    "framing": {"decision_stated": True, "decide_by_named": True,
                "constraints_named": True, "out_of_scope_named": True,
                "classification": "irreversible",
                "stakes_assessed": True},
    "options": {"list": ["adopt vendor A", "build in-house",
                         "do nothing / wait"],
                "includes_status_quo": True,
                "includes_smaller_reversible_step": True},
    "criteria": {"criteria_listed": True,
                 "defined_before_scoring": True,
                 "weights_assigned_before_scoring": True},
    "evaluation": {"method_named": True, "uncertainty_flagged": True,
                   "probabilities_estimable": True,
                   "expected_value_used": True},
    "premortem": {"decision_is_material": True, "conducted": True,
                  "top_risks_hedged": True},
    "rush": {"made_in_rush": False, "made_in_a_mood": False},
    "log": {"choice_recorded": True, "rationale_recorded": True,
            "assumptions_recorded": True, "review_date_set": True,
            "communicated_with_why": True},
}


class VerdictTests(unittest.TestCase):
    def test_clear_record_is_trap_clear(self):
        """Compute v = evaluate(copy.deepcopy(CLEAR)); assert v['verdict'] == 'TRAP_CLEAR'; assert all((s
        == 'pass' for s in v['sections'].values())) is truthy; assert len(v['checks']) == 24."""
        v = evaluate(copy.deepcopy(CLEAR))
        self.assertEqual(v["verdict"], "TRAP_CLEAR")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(len(v["checks"]), 24)

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(CLEAR)); assert 'VERDICT: TRAP_CLEAR' in stamp(v)."""
        v = evaluate(copy.deepcopy(CLEAR))
        self.assertIn("VERDICT: TRAP_CLEAR", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])

    def test_false_binary_two_options_fails(self):
        """Work from a deep copy of CLEAR as m; set m['options']['list'] to ['adopt vendor A', 'build in-
        house']; compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['options'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["options"]["list"] = ["adopt vendor A", "build in-house"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["options"], "fail")

    def test_options_not_a_list_is_rejected(self):
        # Corrected under the coordinator's F1 ruling (was
        # test_options_not_a_list_fails, asserting a TRAPS_PRESENT
        # verdict over a wrong-typed documented field): a non-list
        # options.list is a type violation, rejected before any
        # verdict is computed.
        """Work from a deep copy of CLEAR as m; set m['options']['list'] to 'adopt vendor A'; expect
        ValueError to be raised by: call evaluate(m); assert 'options.list' in str(ctx.exception)."""
        m = copy.deepcopy(CLEAR)
        m["options"]["list"] = "adopt vendor A"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("options.list", str(ctx.exception))

    def test_missing_status_quo_option_fails(self):
        """Work from a deep copy of CLEAR as m; set m['options']['includes_status_quo'] to False; compute v
        = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert v['sections']['options'] ==
        'fail'."""
        m = copy.deepcopy(CLEAR)
        m["options"]["includes_status_quo"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["options"], "fail")

    def test_missing_smaller_reversible_step_fails(self):
        """Work from a deep copy of CLEAR as m; set m['options']['includes_smaller_reversible_step'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'."""
        m = copy.deepcopy(CLEAR)
        m["options"]["includes_smaller_reversible_step"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")

    def test_criteria_defined_after_scores_fails(self):
        """Work from a deep copy of CLEAR as m; set m['criteria']['defined_before_scoring'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['criteria_before_evaluation'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["criteria"]["defined_before_scoring"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["criteria_before_evaluation"],
                         "fail")

    def test_weights_fitted_after_scoring_fails(self):
        """Work from a deep copy of CLEAR as m; set m['criteria']['weights_assigned_before_scoring'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['criteria_before_evaluation'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["criteria"]["weights_assigned_before_scoring"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["criteria_before_evaluation"],
                         "fail")

    def test_unflagged_uncertainty_fails(self):
        """Work from a deep copy of CLEAR as m; set m['evaluation']['uncertainty_flagged'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['evaluation_and_uncertainty'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["evaluation"]["uncertainty_flagged"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["evaluation_and_uncertainty"],
                         "fail")

    def test_estimable_probabilities_without_expected_value_fails(self):
        """Work from a deep copy of CLEAR as m; set m['evaluation']['expected_value_used'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['evaluation_and_uncertainty'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["evaluation"]["expected_value_used"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["evaluation_and_uncertainty"],
                         "fail")

    def test_non_estimable_probabilities_pass_ev_check_as_not_applicable(
            self):
        """Work from a deep copy of CLEAR as m; set m['evaluation']['probabilities_estimable'] to False;
        remove m['evaluation']['expected_value_used']; compute v = evaluate(m); assert v['verdict'] ==
        'TRAP_CLEAR'."""
        m = copy.deepcopy(CLEAR)
        m["evaluation"]["probabilities_estimable"] = False
        del m["evaluation"]["expected_value_used"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAP_CLEAR")

    def test_material_decision_without_premortem_fails(self):
        """Work from a deep copy of CLEAR as m; set m['premortem']['conducted'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert v['sections']['pre_mortem'] ==
        'fail'."""
        m = copy.deepcopy(CLEAR)
        m["premortem"]["conducted"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["pre_mortem"], "fail")

    def test_immaterial_decision_passes_premortem_as_not_applicable(self):
        """Work from a deep copy of CLEAR as m; set m['premortem']['decision_is_material'] to False; remove
        m['premortem']['conducted']; remove m['premortem']['top_risks_hedged']; compute v = evaluate(m);
        assert v['verdict'] == 'TRAP_CLEAR'."""
        m = copy.deepcopy(CLEAR)
        m["premortem"]["decision_is_material"] = False
        del m["premortem"]["conducted"]
        del m["premortem"]["top_risks_hedged"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAP_CLEAR")

    def test_irreversible_decision_in_a_rush_fails(self):
        """Work from a deep copy of CLEAR as m; set m['rush']['made_in_rush'] to True; compute v =
        evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert v['sections']['rush_and_mood_trap']
        == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["rush"]["made_in_rush"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["rush_and_mood_trap"], "fail")

    def test_irreversible_decision_in_a_mood_fails(self):
        """Work from a deep copy of CLEAR as m; set m['rush']['made_in_a_mood'] to True; compute v =
        evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert v['sections']['rush_and_mood_trap']
        == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["rush"]["made_in_a_mood"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["rush_and_mood_trap"], "fail")

    def test_reversible_decision_passes_rush_trap_as_not_applicable(self):
        """Work from a deep copy of CLEAR as m; set m['framing']['classification'] to 'reversible'; set
        m['rush']['made_in_rush'] to True; set m['rush']['made_in_a_mood'] to True; compute v =
        evaluate(m); assert v['verdict'] == 'TRAP_CLEAR'; assert v['sections']['rush_and_mood_trap'] ==
        'pass'."""
        m = copy.deepcopy(CLEAR)
        m["framing"]["classification"] = "reversible"
        m["rush"]["made_in_rush"] = True
        m["rush"]["made_in_a_mood"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAP_CLEAR")
        self.assertEqual(v["sections"]["rush_and_mood_trap"], "pass")

    def test_invalid_classification_fails(self):
        """Work from a deep copy of CLEAR as m; set m['framing']['classification'] to 'permanent-ish';
        compute v = evaluate(m); assert v['verdict'] == 'TRAPS_PRESENT'; assert
        v['sections']['framing_and_classification'] == 'fail'."""
        m = copy.deepcopy(CLEAR)
        m["framing"]["classification"] = "permanent-ish"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "TRAPS_PRESENT")
        self.assertEqual(v["sections"]["framing_and_classification"],
                         "fail")

    def test_absent_log_is_insufficient_not_failed(self):
        """Work from a deep copy of CLEAR as m; remove m['log']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['decision_log_and_review'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(CLEAR)
        del m["log"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["decision_log_and_review"],
                         "insufficient_evidence")


class MalformedTypeTests(unittest.TestCase):
    """F1 regression (external verification Wave 1): a documented
    field present with the wrong JSON type is rejected with
    ValueError naming the field — never evaluated into a verdict.
    The first case mirrors the recorded external malformed input."""

    def test_recorded_malformed_case_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'decision': 'Malformed input', 'framing':
        {'classification': 123},…); assert 'framing.classification' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"decision": "Malformed input",
                      "framing": {"classification": 123},
                      "options": "not-a-list"})
        self.assertIn("framing.classification", str(ctx.exception))

    def test_options_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'decision': 'Malformed input', 'options':
        'not-a-list'}); assert 'options' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"decision": "Malformed input",
                      "options": "not-a-list"})
        self.assertIn("options", str(ctx.exception))

    def test_option_entry_as_number_rejected(self):
        """Work from a deep copy of CLEAR as m; set m['options']['list'] to ['adopt vendor A', 42, 'do
        nothing']; expect ValueError to be raised by: call evaluate(m); assert 'options.list[1]' in
        str(ctx.exception)."""
        m = copy.deepcopy(CLEAR)
        m["options"]["list"] = ["adopt vendor A", 42, "do nothing"]
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("options.list[1]", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of CLEAR as m; set m['rush']['made_in_rush'] to 'no'; expect ValueError to
        be raised by: call evaluate(m); assert 'rush.made_in_rush' in str(ctx.exception)."""
        m = copy.deepcopy(CLEAR)
        m["rush"]["made_in_rush"] = "no"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("rush.made_in_rush", str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of CLEAR as m; set m['log'] to None; expect ValueError to be raised by:
        call evaluate(m); assert 'log' in str(ctx.exception)."""
        m = copy.deepcopy(CLEAR)
        m["log"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("log", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
