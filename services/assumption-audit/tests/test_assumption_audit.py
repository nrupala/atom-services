import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from assumption_audit import evaluate, stamp  # noqa: E402

SOUND = {
    "decision": "hire-or-not for the support lead role",
    "framing": {"decision_named": True, "options_listed": True,
                "decision_maker_identified": True,
                "objective_defined": True},
    "preset": {"criteria_set_before_data": True,
               "default_action_set": True,
               "change_threshold_set_before_data": True},
    "loss": {"framed_each_direction": True,
             "threshold_reflects_asymmetry": True},
    "rigor": {"stakes_assessed": True, "reversibility_assessed": True,
              "effort_matched": True},
    "data": {"exploratory_confirmatory_separated": True,
             "conclusion_not_from_inspiring_data": True,
             "evidence_could_change_decision": True, "roles_clear": True},
    "review": {"conducted": True,
               "separates_decision_from_outcome": True},
}


class VerdictTests(unittest.TestCase):
    def test_sound_manifest_is_sound(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); assert v['verdict'] == 'SOUND'; assert all((s ==
        'pass' for s in v['sections'].values())) is truthy."""
        v = evaluate(copy.deepcopy(SOUND))
        self.assertEqual(v["verdict"], "SOUND")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))

    def test_criteria_set_after_seeing_data_fails(self):
        """Work from a deep copy of SOUND as m; set m['preset']['criteria_set_before_data'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert
        v['sections']['preset_criteria'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["preset"]["criteria_set_before_data"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["preset_criteria"], "fail")

    def test_no_default_action_fails(self):
        """Work from a deep copy of SOUND as m; set m['preset']['default_action_set'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["preset"]["default_action_set"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")

    def test_no_change_my_mind_threshold_fails(self):
        """Work from a deep copy of SOUND as m; set m['preset']['change_threshold_set_before_data'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert
        v['sections']['preset_criteria'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["preset"]["change_threshold_set_before_data"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["preset_criteria"], "fail")

    def test_loss_framed_one_way_only_fails(self):
        """Work from a deep copy of SOUND as m; set m['loss']['framed_each_direction'] to False; compute v
        = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['loss_function'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["loss"]["framed_each_direction"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["loss_function"], "fail")

    def test_threshold_ignoring_asymmetric_costs_fails(self):
        """Work from a deep copy of SOUND as m; set m['loss']['threshold_reflects_asymmetry'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["loss"]["threshold_reflects_asymmetry"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")

    def test_reversibility_not_assessed_fails_rigor(self):
        """Work from a deep copy of SOUND as m; set m['rigor']['reversibility_assessed'] to False; compute
        v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['rigor_sizing'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["rigor"]["reversibility_assessed"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["rigor_sizing"], "fail")

    def test_conclusion_from_inspiring_data_fails(self):
        """Work from a deep copy of SOUND as m; set m['data']['conclusion_not_from_inspiring_data'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert
        v['sections']['data_discipline'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["data"]["conclusion_not_from_inspiring_data"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["data_discipline"], "fail")

    def test_decorative_evidence_fails(self):
        """Work from a deep copy of SOUND as m; set m['data']['evidence_could_change_decision'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["data"]["evidence_could_change_decision"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")

    def test_analyst_making_the_call_fails_roles(self):
        """Work from a deep copy of SOUND as m; set m['data']['roles_clear'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["data"]["roles_clear"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")

    def test_resulting_in_review_fails(self):
        """Work from a deep copy of SOUND as m; set m['review']['separates_decision_from_outcome'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['review']
        == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["review"]["separates_decision_from_outcome"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["review"], "fail")

    def test_single_foregone_option_fails_framing(self):
        """Work from a deep copy of SOUND as m; set m['framing']['options_listed'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['framing'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["framing"]["options_listed"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["framing"], "fail")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of SOUND as m; remove m['loss']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['loss_function'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(SOUND)
        del m["loss"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["loss_function"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); assert 'VERDICT: SOUND' in stamp(v)."""
        v = evaluate(copy.deepcopy(SOUND))
        self.assertIn("VERDICT: SOUND", stamp(v))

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
        """Expect ValueError to be raised by: call evaluate({'decision': 'Malformed test', 'framing': 'not-
        an-object', 'preset'…); assert 'framing' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"decision": "Malformed test",
                      "framing": "not-an-object",
                      "preset": {"criteria_set_before_data":
                                 "should-be-boolean"}})
        self.assertIn("framing", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'framing': 'not-an-object'}); assert 'framing'
        in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"framing": "not-an-object"})
        self.assertIn("framing", str(ctx.exception))

    def test_preset_leaf_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'preset': {'criteria_set_before_data':
        'should-be-boolean'}}); assert 'preset.criteria_set_before_data' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"preset": {"criteria_set_before_data":
                                 "should-be-boolean"}})
        self.assertIn("preset.criteria_set_before_data",
                      str(ctx.exception))

    def test_decision_as_number_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'decision': 42}); assert 'decision' in
        str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"decision": 42})
        self.assertIn("decision", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of SOUND as m; set m['review']['conducted'] to 'yes'; expect ValueError to
        be raised by: call evaluate(m); assert 'review.conducted' in str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["review"]["conducted"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("review.conducted", str(ctx.exception))

    def test_null_field_rejected(self):
        """Work from a deep copy of SOUND as m; set m['loss'] to None; expect ValueError to be raised by:
        call evaluate(m); assert 'loss' in str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["loss"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("loss", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
