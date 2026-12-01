import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from predictive_maintenance_failure_risk_assessment import (  # noqa: E402
    evaluate,
    stamp,
)

SOUND = {
    "asset": "main air compressor motor, plant 2",
    "strategy": {"asset_criticality_assessed": True,
                 "failure_cost_assessed": True,
                 "matched_to_criticality_and_failure_cost": True,
                 "pdm_justified_for_asset": True},
    "pf_curve": {"detectable_point_identified": True,
                 "detection_early_in_window": True,
                 "planning_runway_sufficient": True},
    "monitoring": {"techniques_matched_to_failure_modes": True,
                   "sensor_coverage_covers_failure_modes": True,
                   "operating_parameters_monitored": True},
    "prediction": {"healthy_baseline_established": True,
                   "anomaly_detection_or_rul_in_place": True,
                   "fault_labels_available_or_imbalance_handled": True,
                   "uncertainty_reported": True,
                   "thresholds_tuned_to_missed_failure_vs_false_alarm_cost":
                   True},
    "reliability": {"fmea_completed": True,
                    "prioritised_by_severity_occurrence_detectability": True,
                    "rcm_strategy_per_failure_mode": True,
                    "mtbf_mttr_tracked": True,
                    "fmea_and_engineering_judgement_not_replaced": True},
    "integration": {"sensor_quality_and_calibration_verified": True,
                    "leakage_label_scarcity_and_drift_watched": True,
                    "edge_vs_cloud_inference_decided": True,
                    "work_orders_closed_into_cmms": True},
}


class VerdictTests(unittest.TestCase):
    def test_sound_manifest_is_assessment_sound(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); assert v['verdict'] == 'ASSESSMENT_SOUND'; assert
        all((s == 'pass' for s in v['sections'].values())) is truthy; assert len(v['checks']) == 24."""
        v = evaluate(copy.deepcopy(SOUND))
        self.assertEqual(v["verdict"], "ASSESSMENT_SOUND")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(len(v["checks"]), 24)

    def test_criticality_not_assessed_fails_strategy(self):
        """Work from a deep copy of SOUND as m; set m['strategy']['asset_criticality_assessed'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['strategy_fit'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["strategy"]["asset_criticality_assessed"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["strategy_fit"], "fail")

    def test_pdm_on_unjustified_asset_fails(self):
        """Work from a deep copy of SOUND as m; set m['strategy']['pdm_justified_for_asset'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['strategy_fit'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["strategy"]["pdm_justified_for_asset"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["strategy_fit"], "fail")

    def test_strategy_not_matched_to_failure_cost_fails(self):
        """Work from a deep copy of SOUND as m; set
        m['strategy']['matched_to_criticality_and_failure_cost'] to False; compute v = evaluate(m);
        assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["strategy"]["matched_to_criticality_and_failure_cost"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_detectable_point_not_identified_fails_pf_window(self):
        """Work from a deep copy of SOUND as m; set m['pf_curve']['detectable_point_identified'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['pf_window'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["pf_curve"]["detectable_point_identified"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["pf_window"], "fail")

    def test_detection_late_in_window_fails(self):
        """Work from a deep copy of SOUND as m; set m['pf_curve']['detection_early_in_window'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['pf_window'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["pf_curve"]["detection_early_in_window"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["pf_window"], "fail")

    def test_techniques_not_matched_to_failure_modes_fails(self):
        """Work from a deep copy of SOUND as m; set m['monitoring']['techniques_matched_to_failure_modes']
        to False; compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['condition_monitoring'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["monitoring"]["techniques_matched_to_failure_modes"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["condition_monitoring"], "fail")

    def test_operating_parameters_not_monitored_fails(self):
        """Work from a deep copy of SOUND as m; set m['monitoring']['operating_parameters_monitored'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["monitoring"]["operating_parameters_monitored"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_no_healthy_baseline_fails_prediction(self):
        """Work from a deep copy of SOUND as m; set m['prediction']['healthy_baseline_established'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['prediction'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["prediction"]["healthy_baseline_established"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["prediction"], "fail")

    def test_fault_classification_without_labels_fails(self):
        """Work from a deep copy of SOUND as m; set
        m['prediction']['fault_labels_available_or_imbalance_handled'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert v['sections']['prediction'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["prediction"]["fault_labels_available_or_imbalance_handled"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["prediction"], "fail")

    def test_thresholds_ignoring_false_alarm_cost_fails(self):
        """Work from a deep copy of SOUND as m; set
        m['prediction']['thresholds_tuned_to_missed_failure_vs_false_alarm_cost'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["prediction"][
            "thresholds_tuned_to_missed_failure_vs_false_alarm_cost"
        ] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_uncertainty_not_reported_fails(self):
        """Work from a deep copy of SOUND as m; set m['prediction']['uncertainty_reported'] to False;
        compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["prediction"]["uncertainty_reported"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_no_fmea_fails_reliability(self):
        """Work from a deep copy of SOUND as m; set m['reliability']['fmea_completed'] to False; compute v
        = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['reliability_frame'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["reliability"]["fmea_completed"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["reliability_frame"], "fail")

    def test_no_rpn_prioritisation_fails(self):
        """Work from a deep copy of SOUND as m; set
        m['reliability']['prioritised_by_severity_occurrence_detectability'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["reliability"][
            "prioritised_by_severity_occurrence_detectability"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_black_box_replacing_judgement_fails(self):
        """Work from a deep copy of SOUND as m; set
        m['reliability']['fmea_and_engineering_judgement_not_replaced'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert
        v['sections']['reliability_frame'] == 'fail'."""
        m = copy.deepcopy(SOUND)
        m["reliability"][
            "fmea_and_engineering_judgement_not_replaced"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["reliability_frame"], "fail")

    def test_uncalibrated_sensors_fail_integration(self):
        """Work from a deep copy of SOUND as m; set
        m['integration']['sensor_quality_and_calibration_verified'] to False; compute v = evaluate(m);
        assert v['verdict'] == 'ASSESSMENT_UNSOUND'; assert v['sections']['data_and_integration'] ==
        'fail'."""
        m = copy.deepcopy(SOUND)
        m["integration"]["sensor_quality_and_calibration_verified"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")
        self.assertEqual(v["sections"]["data_and_integration"], "fail")

    def test_open_loop_work_orders_fail(self):
        """Work from a deep copy of SOUND as m; set m['integration']['work_orders_closed_into_cmms'] to
        False; compute v = evaluate(m); assert v['verdict'] == 'ASSESSMENT_UNSOUND'."""
        m = copy.deepcopy(SOUND)
        m["integration"]["work_orders_closed_into_cmms"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "ASSESSMENT_UNSOUND")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of SOUND as m; remove m['reliability']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert v['sections']['reliability_frame'] ==
        'insufficient_evidence'."""
        m = copy.deepcopy(SOUND)
        del m["reliability"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["reliability_frame"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(SOUND)); assert 'VERDICT: ASSESSMENT_SOUND' in stamp(v)."""
        v = evaluate(copy.deepcopy(SOUND))
        self.assertIn("VERDICT: ASSESSMENT_SOUND", stamp(v))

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
        """Expect ValueError to be raised by: call evaluate({'asset': 12345, 'strategy':
        'invalid_string_instead_of_object'}); assert 'asset' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"asset": 12345,
                      "strategy": "invalid_string_instead_of_object"})
        self.assertIn("asset", str(ctx.exception))

    def test_asset_as_number_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'asset': 12345}); assert 'asset' in
        str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"asset": 12345})
        self.assertIn("asset", str(ctx.exception))

    def test_section_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'strategy':
        'invalid_string_instead_of_object'}); assert 'strategy' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"strategy": "invalid_string_instead_of_object"})
        self.assertIn("strategy", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of SOUND as m; set m['reliability']['fmea_completed'] to 'yes'; expect
        ValueError to be raised by: call evaluate(m); assert 'reliability.fmea_completed' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["reliability"]["fmea_completed"] = "yes"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("reliability.fmea_completed", str(ctx.exception))

    def test_boolean_leaf_as_number_rejected(self):
        """Work from a deep copy of SOUND as m; set m['prediction']['uncertainty_reported'] to 1; expect
        ValueError to be raised by: call evaluate(m); assert 'prediction.uncertainty_reported' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["prediction"]["uncertainty_reported"] = 1
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("prediction.uncertainty_reported",
                      str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of SOUND as m; set m['integration'] to None; expect ValueError to be
        raised by: call evaluate(m); assert 'integration' in str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["integration"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("integration", str(ctx.exception))

    def test_null_leaf_rejected(self):
        """Work from a deep copy of SOUND as m; set m['strategy']['failure_cost_assessed'] to None; expect
        ValueError to be raised by: call evaluate(m); assert 'strategy.failure_cost_assessed' in
        str(ctx.exception)."""
        m = copy.deepcopy(SOUND)
        m["strategy"]["failure_cost_assessed"] = None
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("strategy.failure_cost_assessed",
                      str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
