import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from release_pack_changelog_seal_rollback import evaluate, stamp  # noqa: E402

SHA256_A = "a" * 64
SHA256_B = "0123456789abcdef" * 4
SHA512_C = "f" * 128

COMPLETE = {
    "release_label": "gateway-2.4.0",
    "version_detail": {"declared_version": "2.4.0",
                       "previous_version": "2.3.1",
                       "bump_kind": "minor",
                       "breaking_change_in_pack": False},
    "changelog_pack": {"keep_a_changelog_layout_followed": True,
                       "unreleased_backlog_maintained_continuously": True,
                       "pack_release_notes_state_why_changes_matter": True,
                       "pack_breaking_items_pair_migration_steps": True},
    "changelog_entries": [
        {"entry_heading": "Faster sync engine",
         "entry_category": "Added", "entry_summary_present": True,
         "entry_version_heading": "2.4.0"},
        {"entry_heading": "Token refresh race",
         "entry_category": "Fixed", "entry_summary_present": True,
         "entry_version_heading": "2.4.0"},
    ],
    "seal_record": {"pack_artifacts_hashed_and_signed_declared": True,
                    "seal_manifest_generated_from_build_outputs": True,
                    "declared_sealed_artifact_total": 2},
    "sealed_artifacts": [
        {"artifact_filename": "gateway-2.4.0-linux.tar.gz",
         "checksum_algorithm": "sha256", "checksum_value": SHA256_A,
         "signature_recorded": True},
        {"artifact_filename": "gateway-2.4.0-macos.tar.gz",
         "checksum_algorithm": "sha512", "checksum_value": SHA512_C,
         "signature_recorded": True},
    ],
    "tag_and_attachment": {
        "pack_tag_created_as_annotated": True,
        "pack_tag_signature_recorded_when_signing_key_exists": True,
        "seal_manifest_attached_to_pack_record": True,
        "signature_file_attached_to_pack_record": True,
        "pack_checksums_rechecked_before_announcement": True},
    "rollback_detail": {
        "rollback_path_written_before_rollout_began": True,
        "rollback_sequence_is_executable_as_written": True,
        "rollback_trigger_conditions_named_in_pack": True},
    "rollback_steps": [
        {"step_label": "Drain canary nodes", "step_order": 1,
         "step_action_recorded": True,
         "step_verification_recorded": True},
        {"step_label": "Restore previous build", "step_order": 2,
         "step_action_recorded": True,
         "step_verification_recorded": True},
    ],
    "rollout_record": {
        "rollout_staging_or_canary_declared_for_pack": True,
        "rollout_approver_recorded_for_pack": True,
        "defined_health_window_stated_for_pack": True,
        "post_release_health_verification_completed_for_pack": True,
        "post_release_discrepancies_logged_for_pack": True},
    "red_lines": {"untagged_pack_release_present": False,
                  "published_history_rewrite_present": False,
                  "unattended_pack_deploy_present": False},
}


def check_status(v, name):
    """Return the result of next((c['status'] for c in v['checks'] if c['check'] == name))."""
    return next(c["status"] for c in v["checks"] if c["check"] == name)


class VerdictTests(unittest.TestCase):
    def test_complete_manifest_is_ready(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert v['verdict'] ==
        'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY'; assert all((s == 'pass' for s in
        v['sections'].values())) is truthy; assert len(v['checks']) == 41; assert v['computed_status']
        == 'within_stated_limits_on_declared_evidence'; assert v['changelog_entries_count'] == 2; assert
        v['sealed_artifacts_count'] == 2; assert v['rollback_steps_count'] == 2; assert
        v['changelog_summary_coverage'] == '1.000000'; assert v['recognised_category_coverage'] ==
        '1.000000'; assert v['checksum_format_coverage'] == '1.000000'; assert v['signature_coverage']
        == '1.000000'; assert v['rollback_action_coverage'] == '1.000000'; assert
        v['rollback_verification_coverage'] == '1.000000'; assert
        v['duplicate_changelog_entry_headings'] == []; assert v['duplicate_sealed_artifact_filenames']
        == []; assert v['duplicate_rollback_step_labels'] == []."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertEqual(
            v["verdict"], "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(len(v["checks"]), 41)
        self.assertEqual(v["computed_status"],
                         "within_stated_limits_on_declared_evidence")
        self.assertEqual(v["changelog_entries_count"], 2)
        self.assertEqual(v["sealed_artifacts_count"], 2)
        self.assertEqual(v["rollback_steps_count"], 2)
        self.assertEqual(v["changelog_summary_coverage"], "1.000000")
        self.assertEqual(v["recognised_category_coverage"], "1.000000")
        self.assertEqual(v["checksum_format_coverage"], "1.000000")
        self.assertEqual(v["signature_coverage"], "1.000000")
        self.assertEqual(v["rollback_action_coverage"], "1.000000")
        self.assertEqual(v["rollback_verification_coverage"], "1.000000")
        self.assertEqual(v["duplicate_changelog_entry_headings"], [])
        self.assertEqual(v["duplicate_sealed_artifact_filenames"], [])
        self.assertEqual(v["duplicate_rollback_step_labels"], [])

    def test_malformed_version_fails_section1(self):
        """Work from a deep copy of COMPLETE as m; set m['version_detail']['declared_version'] to '2.4';
        compute v = evaluate(m); assert v['verdict'] ==
        'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY'; assert
        v['sections']['version_stamp_and_bump_classification'] == 'fail'; assert check_status(v,
        'pack_version_is_wellformed_semver') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["version_detail"]["declared_version"] = "2.4"
        v = evaluate(m)
        self.assertEqual(
            v["verdict"], "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY")
        self.assertEqual(
            v["sections"]["version_stamp_and_bump_classification"], "fail")
        self.assertEqual(
            check_status(v, "pack_version_is_wellformed_semver"), "fail")

    def test_version_not_advancing_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['version_detail']['declared_version'] to '2.3.1';
        set m['version_detail']['bump_kind'] to 'patch'; compute v = evaluate(m); assert check_status(v,
        'pack_version_advances_from_previous_declared_version') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["version_detail"]["declared_version"] = "2.3.1"
        m["version_detail"]["bump_kind"] = "patch"
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "pack_version_advances_from_previous_declared_version"),
            "fail")

    def test_bump_kind_mismatching_delta_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['version_detail']['bump_kind'] to 'patch'; compute
        v = evaluate(m); assert check_status(v, 'pack_bump_kind_matches_version_delta') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["version_detail"]["bump_kind"] = "patch"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "pack_bump_kind_matches_version_delta"),
            "fail")

    def test_breaking_change_without_major_bump_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['version_detail']['breaking_change_in_pack'] to
        True; compute v = evaluate(m); assert check_status(v,
        'pack_bump_kind_follows_declared_breaking_flag') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["version_detail"]["breaking_change_in_pack"] = True
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "pack_bump_kind_follows_declared_breaking_flag"),
            "fail")

    def test_major_bump_with_breaking_change_passes(self):
        """Work from a deep copy of COMPLETE as m; call m['version_detail'].update({'declared_version':
        '3.0.0', 'bump_kind': 'major', 'breaking_chang…); for each entry in m['changelog_entries']: set
        entry['entry_version_heading'] to '3.0.0'; compute v = evaluate(m); assert v['verdict'] ==
        'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY'."""
        m = copy.deepcopy(COMPLETE)
        m["version_detail"].update(
            {"declared_version": "3.0.0", "bump_kind": "major",
             "breaking_change_in_pack": True})
        for entry in m["changelog_entries"]:
            entry["entry_version_heading"] = "3.0.0"
        v = evaluate(m)
        self.assertEqual(
            v["verdict"], "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY")

    def test_unrecognised_changelog_category_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['changelog_entries'][0]['entry_category'] to
        'Tweaked'; compute v = evaluate(m); assert v['sections']['changelog_pack_completeness'] ==
        'fail'; assert check_status(v, 'every_changelog_entry_uses_recognised_category') == 'fail';
        assert v['changelog_entries_with_unrecognised_category'] == ['Faster sync engine']; assert
        v['recognised_category_coverage'] == '0.500000'."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_entries"][0]["entry_category"] = "Tweaked"
        v = evaluate(m)
        self.assertEqual(v["sections"]["changelog_pack_completeness"],
                         "fail")
        self.assertEqual(
            check_status(
                v, "every_changelog_entry_uses_recognised_category"),
            "fail")
        self.assertEqual(
            v["changelog_entries_with_unrecognised_category"],
            ["Faster sync engine"])
        self.assertEqual(v["recognised_category_coverage"], "0.500000")

    def test_entry_without_summary_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['changelog_entries'][1]['entry_summary_present']
        to False; compute v = evaluate(m); assert check_status(v,
        'every_changelog_entry_carries_summary') == 'fail'; assert
        v['changelog_entries_without_summary'] == ['Token refresh race']; assert
        v['changelog_summary_coverage'] == '0.500000'."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_entries"][1]["entry_summary_present"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "every_changelog_entry_carries_summary"),
            "fail")
        self.assertEqual(v["changelog_entries_without_summary"],
                         ["Token refresh race"])
        self.assertEqual(v["changelog_summary_coverage"], "0.500000")

    def test_entry_filed_under_other_version_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['changelog_entries'][0]['entry_version_heading']
        to '2.3.0'; compute v = evaluate(m); assert check_status(v,
        'every_changelog_entry_filed_under_pack_version') == 'fail'; assert
        v['changelog_entries_filed_under_other_version'] == ['Faster sync engine']."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_entries"][0]["entry_version_heading"] = "2.3.0"
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "every_changelog_entry_filed_under_pack_version"),
            "fail")
        self.assertEqual(
            v["changelog_entries_filed_under_other_version"],
            ["Faster sync engine"])

    def test_duplicate_entry_heading_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['changelog_entries'][1]['entry_heading'] to
        'Faster sync engine'; compute v = evaluate(m); assert check_status(v,
        'no_changelog_entry_heading_duplicated') == 'fail'; assert
        v['duplicate_changelog_entry_headings'] == ['Faster sync engine']."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_entries"][1]["entry_heading"] = "Faster sync engine"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_changelog_entry_heading_duplicated"),
            "fail")
        self.assertEqual(v["duplicate_changelog_entry_headings"],
                         ["Faster sync engine"])

    def test_entry_missing_category_is_missing_evidence(self):
        """Work from a deep copy of COMPLETE as m; remove m['changelog_entries'][0]['entry_category'];
        compute v = evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'every_changelog_entry_uses_recognised_category') == 'missing'; assert
        v['changelog_entries_with_unrecognised_category'] == []."""
        m = copy.deepcopy(COMPLETE)
        del m["changelog_entries"][0]["entry_category"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(
                v, "every_changelog_entry_uses_recognised_category"),
            "missing")
        self.assertEqual(
            v["changelog_entries_with_unrecognised_category"], [])

    def test_empty_changelog_entries_list_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['changelog_entries'] to []; compute v =
        evaluate(m); assert check_status(v, 'changelog_entry_rows_declared') == 'fail'; assert
        v['changelog_entries_count'] == 0; assert v['changelog_summary_coverage'] is None."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_entries"] = []
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "changelog_entry_rows_declared"), "fail")
        self.assertEqual(v["changelog_entries_count"], 0)
        self.assertIsNone(v["changelog_summary_coverage"])

    def test_absent_changelog_entries_list_is_missing_evidence(self):
        """Work from a deep copy of COMPLETE as m; remove m['changelog_entries']; compute v = evaluate(m);
        assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'changelog_entry_rows_declared') == 'missing'; assert v['changelog_entries_count'] is None;
        assert v['duplicate_changelog_entry_headings'] is None."""
        m = copy.deepcopy(COMPLETE)
        del m["changelog_entries"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "changelog_entry_rows_declared"), "missing")
        self.assertIsNone(v["changelog_entries_count"])
        self.assertIsNone(v["duplicate_changelog_entry_headings"])

    def test_malformed_checksum_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][0]['checksum_value'] to
        'abcd'; compute v = evaluate(m); assert v['sections']['seal_manifest_integrity'] == 'fail';
        assert check_status(v, 'every_sealed_artifact_checksum_matches_declared_algorithm_format') ==
        'fail'; assert v['sealed_artifacts_with_malformed_checksum'] == ['gateway-2.4.0-linux.tar.gz'];
        assert v['checksum_format_coverage'] == '0.500000'; assert v['computed_status'] ==
        'outside_stated_limits_on_declared_evidence'."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][0]["checksum_value"] = "abcd"
        v = evaluate(m)
        self.assertEqual(v["sections"]["seal_manifest_integrity"], "fail")
        self.assertEqual(
            check_status(
                v,
                "every_sealed_artifact_checksum_matches_declared_algorithm_format"),
            "fail")
        self.assertEqual(v["sealed_artifacts_with_malformed_checksum"],
                         ["gateway-2.4.0-linux.tar.gz"])
        self.assertEqual(v["checksum_format_coverage"], "0.500000")
        self.assertEqual(v["computed_status"],
                         "outside_stated_limits_on_declared_evidence")

    def test_checksum_algorithm_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][0]['checksum_algorithm'] to
        'sha512'; compute v = evaluate(m); assert check_status(v,
        'every_sealed_artifact_checksum_matches_declared_algorithm_format') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][0]["checksum_algorithm"] = "sha512"
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v,
                "every_sealed_artifact_checksum_matches_declared_algorithm_format"),
            "fail")

    def test_non_hex_checksum_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][1]['checksum_value'] to 'z' *
        128; assert check_status(evaluate(m),
        'every_sealed_artifact_checksum_matches_declared_algorithm_form… == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][1]["checksum_value"] = "z" * 128
        self.assertEqual(
            check_status(
                evaluate(m),
                "every_sealed_artifact_checksum_matches_declared_algorithm_format"),
            "fail")

    def test_artifact_without_signature_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][1]['signature_recorded'] to
        False; compute v = evaluate(m); assert check_status(v,
        'every_sealed_artifact_signature_recorded') == 'fail'; assert
        v['sealed_artifacts_without_signature'] == ['gateway-2.4.0-macos.tar.gz']; assert
        v['signature_coverage'] == '0.500000'."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][1]["signature_recorded"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "every_sealed_artifact_signature_recorded"), "fail")
        self.assertEqual(v["sealed_artifacts_without_signature"],
                         ["gateway-2.4.0-macos.tar.gz"])
        self.assertEqual(v["signature_coverage"], "0.500000")

    def test_duplicate_artifact_filename_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][1]['artifact_filename'] to
        'gateway-2.4.0-linux.tar.gz'; compute v = evaluate(m); assert check_status(v,
        'no_sealed_artifact_filename_duplicated') == 'fail'; assert
        v['duplicate_sealed_artifact_filenames'] == ['gateway-2.4.0-linux.tar.gz']."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][1]["artifact_filename"] = \
            "gateway-2.4.0-linux.tar.gz"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_sealed_artifact_filename_duplicated"),
            "fail")
        self.assertEqual(v["duplicate_sealed_artifact_filenames"],
                         ["gateway-2.4.0-linux.tar.gz"])

    def test_seal_total_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['seal_record']['declared_sealed_artifact_total']
        to 3; compute v = evaluate(m); assert check_status(v,
        'seal_artifact_count_matches_pack_manifest_total') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["seal_record"]["declared_sealed_artifact_total"] = 3
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "seal_artifact_count_matches_pack_manifest_total"),
            "fail")

    def test_empty_sealed_artifacts_list_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'] to []; set
        m['seal_record']['declared_sealed_artifact_total'] to 0; compute v = evaluate(m); assert
        check_status(v, 'sealed_artifact_rows_declared') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"] = []
        m["seal_record"]["declared_sealed_artifact_total"] = 0
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "sealed_artifact_rows_declared"), "fail")

    def test_unattached_signature_file_fails_section4(self):
        """Work from a deep copy of COMPLETE as m; set
        m['tag_and_attachment']['signature_file_attached_to_pack_record'] to False; compute v =
        evaluate(m); assert v['verdict'] == 'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY'; assert
        v['sections']['tag_signature_and_attachment'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["tag_and_attachment"]["signature_file_attached_to_pack_record"] \
            = False
        v = evaluate(m)
        self.assertEqual(v["verdict"],
                         "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY")
        self.assertEqual(
            v["sections"]["tag_signature_and_attachment"], "fail")

    def test_rollback_written_after_rollout_fails_section5(self):
        """Work from a deep copy of COMPLETE as m; set
        m['rollback_detail']['rollback_path_written_before_rollout_began'] to False; compute v =
        evaluate(m); assert v['sections']['rollback_sequence_detail'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_detail"]["rollback_path_written_before_rollout_began"] \
            = False
        v = evaluate(m)
        self.assertEqual(v["sections"]["rollback_sequence_detail"],
                         "fail")

    def test_non_contiguous_step_orders_fail(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][1]['step_order'] to 3; compute v
        = evaluate(m); assert check_status(v, 'rollback_step_orders_form_contiguous_sequence') ==
        'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][1]["step_order"] = 3
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v, "rollback_step_orders_form_contiguous_sequence"),
            "fail")

    def test_duplicate_step_orders_fail(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][1]['step_order'] to 1; assert
        check_status(evaluate(m), 'rollback_step_orders_form_contiguous_sequence') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][1]["step_order"] = 1
        self.assertEqual(
            check_status(
                evaluate(m),
                "rollback_step_orders_form_contiguous_sequence"),
            "fail")

    def test_out_of_order_steps_with_contiguous_orders_pass(self):
        """Work from a deep copy of COMPLETE as m; compute m['rollback_steps'] =
        list(reversed(m['rollback_steps'])); compute v = evaluate(m); assert v['verdict'] ==
        'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"] = list(reversed(m["rollback_steps"]))
        v = evaluate(m)
        self.assertEqual(
            v["verdict"], "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY")

    def test_step_without_action_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][0]['step_action_recorded'] to
        False; compute v = evaluate(m); assert check_status(v, 'every_rollback_step_records_its_action')
        == 'fail'; assert v['rollback_steps_without_action'] == ['Drain canary nodes']; assert
        v['rollback_action_coverage'] == '0.500000'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][0]["step_action_recorded"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "every_rollback_step_records_its_action"),
            "fail")
        self.assertEqual(v["rollback_steps_without_action"],
                         ["Drain canary nodes"])
        self.assertEqual(v["rollback_action_coverage"], "0.500000")

    def test_step_without_verification_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][1]['step_verification_recorded']
        to False; compute v = evaluate(m); assert check_status(v,
        'every_rollback_step_records_post_step_verification') == 'fail'; assert
        v['rollback_steps_without_verification'] == ['Restore previous build']; assert
        v['rollback_verification_coverage'] == '0.500000'."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][1]["step_verification_recorded"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(
                v,
                "every_rollback_step_records_post_step_verification"),
            "fail")
        self.assertEqual(v["rollback_steps_without_verification"],
                         ["Restore previous build"])
        self.assertEqual(v["rollback_verification_coverage"], "0.500000")

    def test_duplicate_step_label_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][1]['step_label'] to 'Drain
        canary nodes'; compute v = evaluate(m); assert check_status(v,
        'no_rollback_step_label_duplicated') == 'fail'; assert v['duplicate_rollback_step_labels'] ==
        ['Drain canary nodes']."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][1]["step_label"] = "Drain canary nodes"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_rollback_step_label_duplicated"),
            "fail")
        self.assertEqual(v["duplicate_rollback_step_labels"],
                         ["Drain canary nodes"])

    def test_step_missing_order_is_missing_evidence(self):
        """Work from a deep copy of COMPLETE as m; remove m['rollback_steps'][0]['step_order']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'rollback_step_orders_form_contiguous_sequence') == 'missing'."""
        m = copy.deepcopy(COMPLETE)
        del m["rollback_steps"][0]["step_order"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(
                v, "rollback_step_orders_form_contiguous_sequence"),
            "missing")

    def test_empty_rollback_steps_list_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'] to []; compute v = evaluate(m);
        assert check_status(v, 'rollback_step_rows_declared') == 'fail'; assert
        v['rollback_steps_count'] == 0."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"] = []
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "rollback_step_rows_declared"), "fail")
        self.assertEqual(v["rollback_steps_count"], 0)

    def test_unstaged_rollout_fails_section6(self):
        """Work from a deep copy of COMPLETE as m; set
        m['rollout_record']['rollout_staging_or_canary_declared_for_pack'] to False; compute v =
        evaluate(m); assert v['sections']['staged_rollout_and_health_record'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["rollout_record"]["rollout_staging_or_canary_declared_for_pack"] \
            = False
        v = evaluate(m)
        self.assertEqual(
            v["sections"]["staged_rollout_and_health_record"], "fail")

    def test_untagged_pack_release_fails_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['untagged_pack_release_present'] to
        True; compute v = evaluate(m); assert check_status(v, 'no_untagged_pack_release_in_record') ==
        'fail'; assert v['sections']['pack_red_lines'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["untagged_pack_release_present"] = True
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_untagged_pack_release_in_record"), "fail")
        self.assertEqual(v["sections"]["pack_red_lines"], "fail")

    def test_history_rewrite_fails_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['published_history_rewrite_present']
        to True; compute v = evaluate(m); assert check_status(v,
        'no_published_history_rewrite_in_record') == 'fail'; assert v['verdict'] ==
        'RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["published_history_rewrite_present"] = True
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_published_history_rewrite_in_record"),
            "fail")
        self.assertEqual(
            v["verdict"], "RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_NOT_READY")

    def test_unattended_deploy_fails_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['unattended_pack_deploy_present'] to
        True; assert check_status(evaluate(m), 'no_unattended_pack_deploy_in_record') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["unattended_pack_deploy_present"] = True
        self.assertEqual(
            check_status(
                evaluate(m), "no_unattended_pack_deploy_in_record"),
            "fail")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of COMPLETE as m; remove m['rollout_record']; compute v = evaluate(m);
        assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['sections']['staged_rollout_and_health_record'] == 'insufficient_evidence'."""
        m = copy.deepcopy(COMPLETE)
        del m["rollout_record"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            v["sections"]["staged_rollout_and_health_record"],
            "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        all((c['status'] == 'missing' for c in v['checks'])) is truthy; assert v['computed_status'] is
        None; assert v['changelog_entries_count'] is None; assert v['sealed_artifacts_count'] is None;
        assert v['rollback_steps_count'] is None; assert v['changelog_summary_coverage'] is None; assert
        v['checksum_format_coverage'] is None; assert v['rollback_action_coverage'] is None."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertTrue(
            all(c["status"] == "missing" for c in v["checks"]))
        self.assertIsNone(v["computed_status"])
        self.assertIsNone(v["changelog_entries_count"])
        self.assertIsNone(v["sealed_artifacts_count"])
        self.assertIsNone(v["rollback_steps_count"])
        self.assertIsNone(v["changelog_summary_coverage"])
        self.assertIsNone(v["checksum_format_coverage"])
        self.assertIsNone(v["rollback_action_coverage"])

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert 'VERDICT:
        RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY' in stamp(v)."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertIn(
            "VERDICT: RELEASE_PACK_CHANGELOG_SEAL_ROLLBACK_READY",
            stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    def test_string_field_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['release_label'] to 12345; expect TypeError to be
        raised by: call evaluate(m); assert 'release_label' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["release_label"] = 12345
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("release_label", str(ctx.exception))

    def test_object_section_as_string_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'version_detail': 'should-be-an-object'});
        assert 'version_detail' in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"version_detail": "should-be-an-object"})
        self.assertIn("version_detail", str(ctx.exception))

    def test_list_field_as_object_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'changelog_entries': {'entry_heading': 'x'}});
        assert 'changelog_entries' in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"changelog_entries": {"entry_heading": "x"}})
        self.assertIn("changelog_entries", str(ctx.exception))

    def test_list_entry_as_string_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'rollback_steps': ['drain']}); assert
        'rollback_steps[0]' in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"rollback_steps": ["drain"]})
        self.assertIn("rollback_steps[0]", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set
        m['changelog_pack']['keep_a_changelog_layout_followed'] to 'yes'; expect TypeError to be raised
        by: call evaluate(m); assert 'changelog_pack.keep_a_changelog_layout_followed' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["changelog_pack"]["keep_a_changelog_layout_followed"] = "yes"
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn(
            "changelog_pack.keep_a_changelog_layout_followed",
            str(ctx.exception))

    def test_number_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['seal_record']['declared_sealed_artifact_total']
        to '2'; expect TypeError to be raised by: call evaluate(m); assert
        'seal_record.declared_sealed_artifact_total' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["seal_record"]["declared_sealed_artifact_total"] = "2"
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn(
            "seal_record.declared_sealed_artifact_total",
            str(ctx.exception))

    def test_nested_list_entry_string_field_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['sealed_artifacts'][0]['checksum_value'] to 42;
        expect TypeError to be raised by: call evaluate(m); assert 'sealed_artifacts[0].checksum_value'
        in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["sealed_artifacts"][0]["checksum_value"] = 42
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("sealed_artifacts[0].checksum_value",
                      str(ctx.exception))

    def test_nested_list_entry_number_field_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['rollback_steps'][1]['step_order'] to 'second';
        expect TypeError to be raised by: call evaluate(m); assert 'rollback_steps[1].step_order' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["rollback_steps"][1]["step_order"] = "second"
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("rollback_steps[1].step_order",
                      str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['tag_and_attachment'] to None; expect TypeError to
        be raised by: call evaluate(m); assert 'tag_and_attachment' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["tag_and_attachment"] = None
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("tag_and_attachment", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
