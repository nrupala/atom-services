import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from honest_seo_audit_intent_map import evaluate, stamp  # noqa: E402

COMPLETE = {
    "site": "example-site",
    "technical": {"crawlable_robots_and_sitemap": True,
                  "core_web_vitals_targets_addressed": True,
                  "mobile_first": True,
                  "https_enabled": True,
                  "canonical_tags_correct": True,
                  "accidental_noindex_or_blocked_paths_present": False,
                  "clean_url_structure": True,
                  "not_found_404s_handled": True},
    "intent": {"audience_questions_mapped": True,
               "intent_type_assigned_per_question": True,
               "prioritization_by_relevance_and_feasibility": True},
    "on_page": {"titles_and_descriptions_specific_and_honest": True,
                "heading_hierarchy_present": True,
                "internal_links_with_descriptive_anchors": True,
                "clickbait_mismatch_present": False,
                "word_count_padding_present": False},
    "pages": [
        {"name": "pricing-guide", "intent": "pricing-questions",
         "intent_type": "commercial", "has_single_intent": True,
         "fully_answers_question": True},
        {"name": "how-it-works", "intent": "how-it-works-questions",
         "intent_type": "informational", "has_single_intent": True,
         "fully_answers_question": True},
        {"name": "buy", "intent": "purchase",
         "intent_type": "transactional", "has_single_intent": True,
         "fully_answers_question": True},
    ],
    "structured_data": {"schema_org_applied_as_applicable": True,
                        "rich_results_validated": True},
    "entity": {"brand_name_contact_consistent": True,
               "real_author_identity_for_professional_content": True,
               "credentials_carried_where_appropriate": True,
               "public_content_sanitization_applied": True},
    "authority": {"useful_assets_created_to_attract_links": True,
                  "relevant_human_outreach_only": True},
    "measurement": {"search_console_and_analytics_wired": True,
                    "search_console_baseline_captured": True,
                    "impressions_clicks_conversions_tracked": True,
                    "queries_gained_lost_tracked": True,
                    "monthly_iteration_cadence": True,
                    "decaying_pages_refreshed_on_schedule": True},
    "ai_era": {
        "structure_and_canonical_answers_designed_for_extraction": True},
    "red_lines": {"cloaking_present": False,
                  "pbn_present": False,
                  "bought_links_present": False,
                  "link_schemes_present": False,
                  "keyword_spam_present": False,
                  "misleading_metadata_present": False,
                  "fake_urgency_present": False},
}


def check_status(v, name):
    """Return the result of next((c['status'] for c in v['checks'] if c['check'] == name))."""
    return next(c["status"] for c in v["checks"] if c["check"] == name)


class VerdictTests(unittest.TestCase):
    def test_complete_manifest_is_sound(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert v['verdict'] == 'HONEST_SEO_MAP_SOUND';
        assert all((s == 'pass' for s in v['sections'].values())) is truthy; assert len(v['checks']) ==
        43; assert v['computed_status'] == 'within_stated_limits_on_declared_evidence'; assert
        v['pages_count'] == 3; assert v['pages_without_single_intent'] == []; assert
        v['single_intent_coverage'] == '1.000000'; assert v['pages_with_invalid_intent_type'] == [];
        assert v['valid_intent_type_coverage'] == '1.000000'; assert v['duplicate_intents'] == [];
        assert v['pages_not_fully_answering'] == []; assert v['full_answer_coverage'] == '1.000000'."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_SOUND")
        self.assertTrue(all(s == "pass" for s in v["sections"].values()))
        self.assertEqual(len(v["checks"]), 43)
        self.assertEqual(v["computed_status"],
                         "within_stated_limits_on_declared_evidence")
        self.assertEqual(v["pages_count"], 3)
        self.assertEqual(v["pages_without_single_intent"], [])
        self.assertEqual(v["single_intent_coverage"], "1.000000")
        self.assertEqual(v["pages_with_invalid_intent_type"], [])
        self.assertEqual(v["valid_intent_type_coverage"], "1.000000")
        self.assertEqual(v["duplicate_intents"], [])
        self.assertEqual(v["pages_not_fully_answering"], [])
        self.assertEqual(v["full_answer_coverage"], "1.000000")

    def test_no_https_fails_technical_section(self):
        """Work from a deep copy of COMPLETE as m; set m['technical']['https_enabled'] to False; compute v
        = evaluate(m); assert v['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'; assert
        v['sections']['technical_foundation'] == 'fail'; assert check_status(v, 'https_enabled') ==
        'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["technical"]["https_enabled"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_NOT_SOUND")
        self.assertEqual(v["sections"]["technical_foundation"], "fail")
        self.assertEqual(check_status(v, "https_enabled"), "fail")

    def test_accidental_noindex_fails(self):
        """Work from a deep copy of COMPLETE as m; set
        m['technical']['accidental_noindex_or_blocked_paths_present'] to True; compute v = evaluate(m);
        assert check_status(v, 'no_accidental_noindex_or_blocked_paths') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["technical"]["accidental_noindex_or_blocked_paths_present"] = True
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_accidental_noindex_or_blocked_paths"),
            "fail")

    def test_canonicals_wrong_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['technical']['canonical_tags_correct'] to False;
        assert evaluate(m)['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'."""
        m = copy.deepcopy(COMPLETE)
        m["technical"]["canonical_tags_correct"] = False
        self.assertEqual(evaluate(m)["verdict"], "HONEST_SEO_MAP_NOT_SOUND")

    def test_vanity_prioritization_fails_intent_section(self):
        """Work from a deep copy of COMPLETE as m; set
        m['intent']['prioritization_by_relevance_and_feasibility'] to False; compute v = evaluate(m);
        assert v['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'; assert
        v['sections']['intent_map_and_on_page_craft'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["intent"]["prioritization_by_relevance_and_feasibility"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_NOT_SOUND")
        self.assertEqual(
            v["sections"]["intent_map_and_on_page_craft"], "fail")

    def test_clickbait_mismatch_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['on_page']['clickbait_mismatch_present'] to True;
        compute v = evaluate(m); assert check_status(v, 'no_clickbait_mismatch') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["on_page"]["clickbait_mismatch_present"] = True
        v = evaluate(m)
        self.assertEqual(check_status(v, "no_clickbait_mismatch"), "fail")

    def test_word_count_padding_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['on_page']['word_count_padding_present'] to True;
        assert check_status(evaluate(m), 'no_word_count_padding') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["on_page"]["word_count_padding_present"] = True
        self.assertEqual(
            check_status(evaluate(m), "no_word_count_padding"), "fail")

    def test_page_without_single_intent_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][0]['has_single_intent'] to False; compute
        v = evaluate(m); assert v['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'; assert check_status(v,
        'every_page_has_single_intent') == 'fail'; assert v['pages_without_single_intent'] == ['pricing-
        guide']; assert v['single_intent_coverage'] == '0.666667'; assert v['computed_status'] ==
        'outside_stated_limits_on_declared_evidence'."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][0]["has_single_intent"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_NOT_SOUND")
        self.assertEqual(
            check_status(v, "every_page_has_single_intent"), "fail")
        self.assertEqual(v["pages_without_single_intent"], ["pricing-guide"])
        self.assertEqual(v["single_intent_coverage"], "0.666667")
        self.assertEqual(v["computed_status"],
                         "outside_stated_limits_on_declared_evidence")

    def test_page_missing_single_intent_field_is_missing_evidence(self):
        """Work from a deep copy of COMPLETE as m; remove m['pages'][0]['has_single_intent']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'every_page_has_single_intent') == 'missing'; assert v['pages_without_single_intent'] == []."""
        m = copy.deepcopy(COMPLETE)
        del m["pages"][0]["has_single_intent"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "every_page_has_single_intent"), "missing")
        self.assertEqual(v["pages_without_single_intent"], [])

    def test_page_with_invalid_intent_type_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][1]['intent_type'] to 'navigational';
        compute v = evaluate(m); assert check_status(v, 'every_page_intent_type_valid') == 'fail';
        assert v['pages_with_invalid_intent_type'] == ['how-it-works']; assert
        v['valid_intent_type_coverage'] == '0.666667'."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][1]["intent_type"] = "navigational"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "every_page_intent_type_valid"), "fail")
        self.assertEqual(v["pages_with_invalid_intent_type"],
                         ["how-it-works"])
        self.assertEqual(v["valid_intent_type_coverage"], "0.666667")

    def test_page_missing_intent_type_is_missing_evidence(self):
        """Work from a deep copy of COMPLETE as m; remove m['pages'][1]['intent_type']; compute v =
        evaluate(m); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'every_page_intent_type_valid') == 'missing'; assert v['pages_with_invalid_intent_type'] == []."""
        m = copy.deepcopy(COMPLETE)
        del m["pages"][1]["intent_type"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "every_page_intent_type_valid"), "missing")
        self.assertEqual(v["pages_with_invalid_intent_type"], [])

    def test_duplicate_intent_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][2]['intent'] to 'pricing-questions';
        compute v = evaluate(m); assert check_status(v, 'no_intent_owned_by_multiple_pages') == 'fail';
        assert v['duplicate_intents'] == ['pricing-questions']."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][2]["intent"] = "pricing-questions"
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "no_intent_owned_by_multiple_pages"), "fail")
        self.assertEqual(v["duplicate_intents"], ["pricing-questions"])

    def test_page_missing_intent_is_missing_for_duplicate_check(self):
        """Work from a deep copy of COMPLETE as m; remove m['pages'][2]['intent']; compute v = evaluate(m);
        assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert check_status(v,
        'no_intent_owned_by_multiple_pages') == 'missing'; assert v['duplicate_intents'] == []."""
        m = copy.deepcopy(COMPLETE)
        del m["pages"][2]["intent"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(
            check_status(v, "no_intent_owned_by_multiple_pages"),
            "missing")
        self.assertEqual(v["duplicate_intents"], [])

    def test_page_not_fully_answering_fails_and_is_named(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][1]['fully_answers_question'] to False;
        compute v = evaluate(m); assert check_status(v, 'every_page_fully_answers_question') == 'fail';
        assert v['pages_not_fully_answering'] == ['how-it-works']; assert v['full_answer_coverage'] ==
        '0.666667'."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][1]["fully_answers_question"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "every_page_fully_answers_question"), "fail")
        self.assertEqual(v["pages_not_fully_answering"], ["how-it-works"])
        self.assertEqual(v["full_answer_coverage"], "0.666667")

    def test_empty_pages_list_fails(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'] to []; compute v = evaluate(m); assert
        check_status(v, 'pages_declared') == 'fail'; assert v['pages_count'] == 0; assert
        v['single_intent_coverage'] is None; assert v['valid_intent_type_coverage'] is None; assert
        v['full_answer_coverage'] is None; assert v['duplicate_intents'] == []."""
        m = copy.deepcopy(COMPLETE)
        m["pages"] = []
        v = evaluate(m)
        self.assertEqual(check_status(v, "pages_declared"), "fail")
        self.assertEqual(v["pages_count"], 0)
        self.assertIsNone(v["single_intent_coverage"])
        self.assertIsNone(v["valid_intent_type_coverage"])
        self.assertIsNone(v["full_answer_coverage"])
        self.assertEqual(v["duplicate_intents"], [])

    def test_schema_not_applied_fails_structured_section(self):
        """Work from a deep copy of COMPLETE as m; set
        m['structured_data']['schema_org_applied_as_applicable'] to False; compute v = evaluate(m);
        assert v['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'; assert
        v['sections']['structured_data_and_entity_clarity'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["structured_data"]["schema_org_applied_as_applicable"] = False
        v = evaluate(m)
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_NOT_SOUND")
        self.assertEqual(
            v["sections"]["structured_data_and_entity_clarity"], "fail")

    def test_no_real_author_identity_fails(self):
        """Work from a deep copy of COMPLETE as m; set
        m['entity']['real_author_identity_for_professional_content'] to False; assert
        evaluate(m)['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'."""
        m = copy.deepcopy(COMPLETE)
        m["entity"]["real_author_identity_for_professional_content"] = False
        self.assertEqual(evaluate(m)["verdict"], "HONEST_SEO_MAP_NOT_SOUND")

    def test_no_baseline_fails_measurement(self):
        """Work from a deep copy of COMPLETE as m; set m['measurement']['search_console_baseline_captured']
        to False; compute v = evaluate(m); assert check_status(v, 'search_console_baseline_captured') ==
        'fail'; assert v['sections']['earned_authority_and_measurement'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["measurement"]["search_console_baseline_captured"] = False
        v = evaluate(m)
        self.assertEqual(
            check_status(v, "search_console_baseline_captured"), "fail")
        self.assertEqual(
            v["sections"]["earned_authority_and_measurement"], "fail")

    def test_extraction_design_missing_fails_ai_era_check(self):
        """Work from a deep copy of COMPLETE as m; set
        m['ai_era']['structure_and_canonical_answers_designed_for_extraction'] to False; assert
        evaluate(m)['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'."""
        m = copy.deepcopy(COMPLETE)
        m["ai_era"][
            "structure_and_canonical_answers_designed_for_extraction"
        ] = False
        self.assertEqual(evaluate(m)["verdict"], "HONEST_SEO_MAP_NOT_SOUND")

    def test_cloaking_fails_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['cloaking_present'] to True; compute
        v = evaluate(m); assert check_status(v, 'no_cloaking') == 'fail'; assert
        v['sections']['white_hat_red_lines'] == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["cloaking_present"] = True
        v = evaluate(m)
        self.assertEqual(check_status(v, "no_cloaking"), "fail")
        self.assertEqual(v["sections"]["white_hat_red_lines"], "fail")

    def test_bought_links_fail_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['bought_links_present'] to True;
        compute v = evaluate(m); assert check_status(v, 'no_bought_links') == 'fail'; assert
        v['verdict'] == 'HONEST_SEO_MAP_NOT_SOUND'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["bought_links_present"] = True
        v = evaluate(m)
        self.assertEqual(check_status(v, "no_bought_links"), "fail")
        self.assertEqual(v["verdict"], "HONEST_SEO_MAP_NOT_SOUND")

    def test_pbn_and_keyword_spam_fail_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['pbn_present'] to True; set
        m['red_lines']['keyword_spam_present'] to True; compute v = evaluate(m); assert check_status(v,
        'no_pbn') == 'fail'; assert check_status(v, 'no_keyword_spam') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["pbn_present"] = True
        m["red_lines"]["keyword_spam_present"] = True
        v = evaluate(m)
        self.assertEqual(check_status(v, "no_pbn"), "fail")
        self.assertEqual(check_status(v, "no_keyword_spam"), "fail")

    def test_fake_urgency_fails_red_lines(self):
        """Work from a deep copy of COMPLETE as m; set m['red_lines']['fake_urgency_present'] to True;
        assert check_status(evaluate(m), 'no_fake_urgency') == 'fail'."""
        m = copy.deepcopy(COMPLETE)
        m["red_lines"]["fake_urgency_present"] = True
        self.assertEqual(
            check_status(evaluate(m), "no_fake_urgency"), "fail")

    def test_absent_evidence_is_insufficient_not_failed(self):
        """Work from a deep copy of COMPLETE as m; remove m['measurement']; compute v = evaluate(m); assert
        v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        v['sections']['earned_authority_and_measurement'] == 'insufficient_evidence'."""
        m = copy.deepcopy(COMPLETE)
        del m["measurement"]
        v = evaluate(m)
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(v["sections"]["earned_authority_and_measurement"],
                         "insufficient_evidence")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['verdict'] == 'INSUFFICIENT_EVIDENCE'; assert
        all((c['status'] == 'missing' for c in v['checks'])) is truthy; assert v['computed_status'] is
        None; assert v['pages_count'] is None; assert v['pages_without_single_intent'] is None; assert
        v['single_intent_coverage'] is None; assert v['pages_with_invalid_intent_type'] is None; assert
        v['valid_intent_type_coverage'] is None; assert v['duplicate_intents'] is None; assert
        v['pages_not_fully_answering'] is None; assert v['full_answer_coverage'] is None."""
        v = evaluate({})
        self.assertEqual(v["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertTrue(
            all(c["status"] == "missing" for c in v["checks"]))
        self.assertIsNone(v["computed_status"])
        self.assertIsNone(v["pages_count"])
        self.assertIsNone(v["pages_without_single_intent"])
        self.assertIsNone(v["single_intent_coverage"])
        self.assertIsNone(v["pages_with_invalid_intent_type"])
        self.assertIsNone(v["valid_intent_type_coverage"])
        self.assertIsNone(v["duplicate_intents"])
        self.assertIsNone(v["pages_not_fully_answering"])
        self.assertIsNone(v["full_answer_coverage"])

    def test_stamp_names_the_verdict(self):
        """Compute v = evaluate(copy.deepcopy(COMPLETE)); assert 'VERDICT: HONEST_SEO_MAP_SOUND' in
        stamp(v)."""
        v = evaluate(copy.deepcopy(COMPLETE))
        self.assertIn("VERDICT: HONEST_SEO_MAP_SOUND", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    def test_string_field_as_number_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['site'] to 12345; expect TypeError to be raised
        by: call evaluate(m); assert 'site' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["site"] = 12345
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("site", str(ctx.exception))

    def test_object_section_as_string_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'technical': 'should-be-an-object'}); assert
        'technical' in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"technical": "should-be-an-object"})
        self.assertIn("technical", str(ctx.exception))

    def test_list_field_as_object_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'pages': {'name': 'pricing-guide'}}); assert
        'pages' in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"pages": {"name": "pricing-guide"}})
        self.assertIn("pages", str(ctx.exception))

    def test_list_entry_as_string_rejected(self):
        """Expect TypeError to be raised by: call evaluate({'pages': ['pricing-guide']}); assert 'pages[0]'
        in str(ctx.exception)."""
        with self.assertRaises(TypeError) as ctx:
            evaluate({"pages": ["pricing-guide"]})
        self.assertIn("pages[0]", str(ctx.exception))

    def test_boolean_leaf_as_string_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['technical']['https_enabled'] to 'yes'; expect
        TypeError to be raised by: call evaluate(m); assert 'technical.https_enabled' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["technical"]["https_enabled"] = "yes"
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("technical.https_enabled", str(ctx.exception))

    def test_nested_list_entry_string_field_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][0]['name'] to 42; expect TypeError to be
        raised by: call evaluate(m); assert 'pages[0].name' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][0]["name"] = 42
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("pages[0].name", str(ctx.exception))

    def test_nested_list_entry_intent_type_as_boolean_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['pages'][1]['intent_type'] to True; expect
        TypeError to be raised by: call evaluate(m); assert 'pages[1].intent_type' in
        str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["pages"][1]["intent_type"] = True
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("pages[1].intent_type", str(ctx.exception))

    def test_null_section_rejected(self):
        """Work from a deep copy of COMPLETE as m; set m['entity'] to None; expect TypeError to be raised
        by: call evaluate(m); assert 'entity' in str(ctx.exception)."""
        m = copy.deepcopy(COMPLETE)
        m["entity"] = None
        with self.assertRaises(TypeError) as ctx:
            evaluate(m)
        self.assertIn("entity", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
