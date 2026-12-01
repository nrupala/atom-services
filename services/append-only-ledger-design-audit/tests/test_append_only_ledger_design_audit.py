import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from append_only_ledger_design_audit import evaluate, stamp  # noqa: E402

SOUND = {
    "ledger_name": "example-ledger",
    "version": "1.0.0",
    "append_only": {
        "events_immutable": True,
        "update_on_posted_entries": False,
        "delete_on_posted_entries": False,
        "no_mutation_paths_verified": True,
        "correction_model": "reversing_entry",
        "corrections_reference_original": True,
        "retention_and_legal_holds": True,
    },
    "money": {
        "moves_money": True,
        "double_entry": True,
        "transaction_sum_zero": True,
        "amount_representation": "integer_minor_units",
        "currency_explicit_per_entry": True,
        "fx_rates_recorded_at_event_time": True,
    },
    "structure": {
        "accounts_entries_transactions": True,
        "transactions_atomic": True,
        "stable_ids": True,
        "event_fields": ["timestamp", "actor", "source"],
    },
    "derived_state": {
        "balances_are_projections": True,
        "projections_recomputable": True,
        "checkpoint_hashes": True,
    },
    "reconciliation": {
        "cadence": "monthly",
        "discrepancy_workflow_recorded": True,
        "unreconciled_period_closed_silently": False,
    },
    "reporting": {
        "audit_queries_who_what_when_why": True,
        "tax_ready_exports": True,
    },
    "security": {"encryption_at_rest": True, "scoped_access": True},
    "recovery": {"restore_drill_done": True,
                 "restore_replay_verified": True},
    "tests": {"balance_invariant_tests": True},
}


class VerdictTests(unittest.TestCase):
    def test_sound_manifest_is_sound(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); assert v['verdict'] == 'SOUND'; assert all((s ==
        'pass' for s in v['sections'].values())) is truthy."""
        v = evaluate(copy.deepcopy(SOUND))
        self.assertEqual(v["verdict"], "SOUND")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))

    def test_update_on_posted_entries_is_a_red_line_fail(self):
        """Work from a deep copy of SOUND as m; set m['append_only']['update_on_posted_entries'] to True;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['append_only']
        == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["append_only"]["update_on_posted_entries"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["append_only"], "fail")

    def test_delete_on_posted_entries_fails(self):
        """Work from a deep copy of SOUND as m; set m['append_only']['delete_on_posted_entries'] to True;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['append_only']
        == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["append_only"]["delete_on_posted_entries"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["append_only"], "fail")

    def test_edit_in_place_correction_model_fails(self):
        """Work from a deep copy of SOUND as m; set m['append_only']['correction_model'] to
        'edit_in_place'; compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert
        v['sections']['append_only'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["append_only"]["correction_model"] = "edit_in_place"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["append_only"], "fail")

    def test_float_money_is_a_red_line_fail(self):
        """Work from a deep copy of SOUND as m; set m['money']['amount_representation'] to 'float'; compute
        v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['money_discipline'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["money"]["amount_representation"] = "float"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["money_discipline"], "fail")

    def test_exact_decimal_money_passes(self):
        """Work from a deep copy of SOUND as m; set m['money']['amount_representation'] to 'exact_decimal';
        compute v = evaluate(m); assert v['verdict'] == 'SOUND'."""
        m = copy.deepcopy(SOUND)
        m["money"]["amount_representation"] = "exact_decimal"
        v = evaluate(m)
        self.assertEqual(v["verdict"], "SOUND")

    def test_single_entry_when_money_moves_fails(self):
        """Work from a deep copy of SOUND as m; set m['money']['double_entry'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'UNSOUND'; assert v['sections']['money_discipline'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["money"]["double_entry"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["money_discipline"], "fail")

    def test_no_money_movement_makes_double_entry_not_applicable(self):
        """Work from a deep copy of SOUND as m; set m['money']['moves_money'] to False; remove
        m['money']['double_entry']; compute v = evaluate(m); assert v['verdict'] == 'SOUND'."""
        m = copy.deepcopy(SOUND)
        m["money"]["moves_money"] = False
        del m["money"]["double_entry"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "SOUND")

    def test_event_missing_actor_field_fails(self):
        """Work from a deep copy of SOUND as m; set m['structure']['event_fields'] to ['timestamp',
        'source']; compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'; assert
        v['sections']['structure_and_derivation'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["structure"]["event_fields"] = ["timestamp", "source"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(v["sections"]["structure_and_derivation"],
                         "fail")

    def test_silently_closed_unreconciled_period_is_a_red_line_fail(self):
        """Work from a deep copy of SOUND as m; set
        m['reconciliation']['unreconciled_period_closed_silently'] to True; compute v = evaluate(m);
        assert v['verdict'] == 'UNSOUND'; assert v['sections']['reconciliation_and_reporting'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["reconciliation"]["unreconciled_period_closed_silently"] = True
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")
        self.assertEqual(
            v["sections"]["reconciliation_and_reporting"], "fail")

    def test_missing_checkpoint_hashes_fails_tamper_evidence(self):
        """Work from a deep copy of SOUND as m; set m['derived_state']['checkpoint_hashes'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["derived_state"]["checkpoint_hashes"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "UNSOUND")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of SOUND as m; remove m['recovery']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['security_and_recovery'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(SOUND)
        del m["recovery"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["security_and_recovery"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); compute text = stamp(v); assert 'VERDICT: SOUND' in
        text; assert 'append_only' in text."""
        v = evaluate(copy.deepcopy(SOUND))
        text = stamp(v)
        self.assertIn("VERDICT: SOUND", text)
        self.assertIn("append_only", text)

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
        """Expect ValueError to be raised by: call evaluate({'ledger_name': 'Malformed Ledger', 'version':
        '1.0.0', 'append_onl…); assert 'append_only' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"ledger_name": "Malformed Ledger",
                      "version": "1.0.0",
                      "append_only": "should_be_an_object"})
        self.assertIn("append_only", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'append_only': 'should_be_an_object'}); assert
        'append_only' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"append_only": "should_be_an_object"})
        self.assertIn("append_only", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of SOUND as m; set m['append_only']['events_immutable'] to 'yes'; expect
        ValueError to be raised by: call evaluate(m); assert 'append_only.events_immutable' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["append_only"]["events_immutable"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("append_only.events_immutable", str(ctx.exception))

    def test_list_field_as_string_rejected(self):
        """Work from a deep copy of SOUND as m; set m['structure']['event_fields'] to 'timestamp'; expect
        ValueError to be raised by: call evaluate(m); assert 'structure.event_fields' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["structure"]["event_fields"] = "timestamp"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("structure.event_fields", str(ctx.exception))

    def test_list_entry_as_number_rejected(self):
        """Work from a deep copy of SOUND as m; set m['structure']['event_fields'] to ['timestamp', 42];
        expect ValueError to be raised by: call evaluate(m); assert 'structure.event_fields[1]' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["structure"]["event_fields"] = ["timestamp", 42]
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("structure.event_fields[1]", str(ctx.exception))

    def test_null_field_rejected(self):
        """Work from a deep copy of SOUND as m; set m['money'] to None; expect ValueError to be raised by:
        call evaluate(m); assert 'money' in str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["money"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("money", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
