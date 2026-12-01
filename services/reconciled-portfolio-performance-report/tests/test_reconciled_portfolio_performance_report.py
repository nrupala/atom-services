import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from reconciled_portfolio_performance_report import (  # noqa: E402
    evaluate, stamp, _fmt,
)

# Beginning 10000; period returns are exactly
# [0.03, -0.064815, 0.038462, 0.056604] (to 6dp) by construction:
# 10300/10000-1, 10100/(10300+500)-1, 10600/10100-1 (wait: base is
# 10100+0), 11200/10600-1. Holdings sum to the final value 11200
# and the ledger transactions net to the declared flows (500).
FULL = {
    "portfolio": "test-portfolio",
    "beginning_value": 10000,
    "period_end_values": [10300, 10100, 10600, 11200],
    "external_flows": [0, 500, 0, 0],
    "benchmark_name": "blend-60-40",
    "benchmark_returns": [0.02, -0.05, 0.04, 0.03],
    "holdings": [
        {"id": "A", "quantity": 10, "price": 600},
        {"id": "B", "quantity": 20, "price": 260},
    ],
    "transactions": [
        {"kind": "contribution", "amount": 500},
    ],
}

SIMPLE = {
    "beginning_value": 1000,
    "period_end_values": [1100, 1210],
    "external_flows": [0, 0],
}


class ReconciledPerformanceTests(unittest.TestCase):
    def test_simple_twr_and_irr_agree_without_flows(self):
        """Compute v = evaluate(copy.deepcopy(SIMPLE)); assert v['status'] == 'complete'; set p to
        v['performance']; assert p['period_returns'] == ['0.100000', '0.100000']; assert
        p['time_weighted_return'] == '0.210000'; assert p['money_weighted_return_per_period'] ==
        '0.100000'; assert p['twr_irr_difference'] == '0.110000'; assert p['mean_period_return'] ==
        '0.100000'; assert p['net_external_flows'] == '0.000000'; assert p['total_gain_after_flows'] ==
        '210.000000'; assert p['value_change'] == '210.000000'."""
        v = evaluate(copy.deepcopy(SIMPLE))
        self.assertEqual(v["status"], "complete")
        p = v["performance"]
        self.assertEqual(p["period_returns"], ["0.100000", "0.100000"])
        self.assertEqual(p["time_weighted_return"], "0.210000")
        # 1000 * 1.1^2 = 1210 exactly at r = 0.1.
        self.assertEqual(p["money_weighted_return_per_period"],
                         "0.100000")
        self.assertEqual(p["twr_irr_difference"], "0.110000")
        self.assertEqual(p["mean_period_return"], "0.100000")
        self.assertEqual(p["net_external_flows"], "0.000000")
        self.assertEqual(p["total_gain_after_flows"], "210.000000")
        self.assertEqual(p["value_change"], "210.000000")

    def test_flow_at_period_beginning_is_excluded_from_return(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 1320], 'exter…); set
        p to v['performance']; assert p['period_returns'] == ['0.100000', '0.100000']; assert
        p['time_weighted_return'] == '0.210000'; assert p['money_weighted_return_per_period'] ==
        '0.100000'; assert p['net_external_flows'] == '100.000000'; assert p['total_gain_after_flows']
        == '220.000000'; assert v['status'] == 'complete'."""
        v = evaluate({
            "beginning_value": 1000,
            "period_end_values": [1100, 1320],
            "external_flows": [0, 100],
        })
        p = v["performance"]
        # 1100/1000 - 1 = 0.1; 1320/(1100+100) - 1 = 0.1.
        self.assertEqual(p["period_returns"], ["0.100000", "0.100000"])
        self.assertEqual(p["time_weighted_return"], "0.210000")
        # 1000*1.1^2 + 100*1.1 = 1320 at r = 0.1.
        self.assertEqual(p["money_weighted_return_per_period"],
                         "0.100000")
        self.assertEqual(p["net_external_flows"], "100.000000")
        self.assertEqual(p["total_gain_after_flows"], "220.000000")
        self.assertEqual(v["status"], "complete")

    def test_full_manifest_is_complete_with_no_gaps(self):
        """Work from a deep copy of FULL as manifest; set computed to
        evaluate(copy.deepcopy(FULL))['performance']; set manifest['declared_returns'] to [float(x) for
        x in computed['period_returns']]; compute v = evaluate(manifest); assert v['status'] ==
        'complete'; assert v['layers'] == {'values': 'present', 'performance': 'present',
        'reconciliation': 'present', 'benchmark':…; set recon to v['reconciliation']; assert
        recon['flows_vs_ledger']['difference'] == '0.000000'; assert
        recon['holdings_vs_declared_value']['difference'] == '0.000000'."""
        manifest = copy.deepcopy(FULL)
        computed = evaluate(copy.deepcopy(FULL))["performance"]
        manifest["declared_returns"] = [
            float(x) for x in computed["period_returns"]]
        v = evaluate(manifest)
        # A declared-vs-computed difference below the 6dp report
        # precision is not a gap (discrepancies are findings).
        self.assertEqual(v["status"], "complete")
        self.assertEqual(v["layers"], {
            "values": "present", "performance": "present",
            "reconciliation": "present", "benchmark": "present",
            "holdings": "present"})
        recon = v["reconciliation"]
        self.assertEqual(
            recon["flows_vs_ledger"]["difference"], "0.000000")
        self.assertEqual(
            recon["holdings_vs_declared_value"]["difference"],
            "0.000000")

    def test_full_holdings_and_benchmark(self):
        """Compute v = evaluate(copy.deepcopy(FULL)); set h to v['holdings']; assert h['total_value'] ==
        '11200.000000'; assert h['largest_holding_id'] == 'A'; assert h['largest_holding_share'] ==
        '0.535714'; assert h['rows'][1]['value'] == '5200.000000'; assert
        h['rows'][1]['share_of_holdings'] == '0.464286'; set b to v['benchmark']; assert b['aligned'] is
        truthy; assert b['name'] == 'blend-60-40'; assert b['total_return'] == '0.037993'; assert
        b['mean_return_per_period'] == '0.010000'."""
        v = evaluate(copy.deepcopy(FULL))
        h = v["holdings"]
        self.assertEqual(h["total_value"], "11200.000000")
        self.assertEqual(h["largest_holding_id"], "A")
        self.assertEqual(h["largest_holding_share"], "0.535714")
        self.assertEqual(h["rows"][1]["value"], "5200.000000")
        self.assertEqual(h["rows"][1]["share_of_holdings"],
                         "0.464286")
        b = v["benchmark"]
        self.assertTrue(b["aligned"])
        self.assertEqual(b["name"], "blend-60-40")
        # 1.02 * 0.95 * 1.04 * 1.03 - 1 = 0.037993 (chain product)
        self.assertEqual(b["total_return"], "0.037993")
        self.assertEqual(b["mean_return_per_period"], "0.010000")

    def test_empty_manifest_is_insufficient_evidence(self):
        """Compute v = evaluate({}); assert v['status'] == 'insufficient_evidence'; assert v['performance']
        is None; assert v['layers']['performance'] == 'absent'; assert len(v['gaps']) == 2."""
        v = evaluate({})
        self.assertEqual(v["status"], "insufficient_evidence")
        self.assertIsNone(v["performance"])
        self.assertEqual(v["layers"]["performance"], "absent")
        self.assertEqual(len(v["gaps"]), 2)

    def test_single_value_is_insufficient_evidence(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100]}); assert v['status']
        == 'insufficient_evidence'; compute v2 = evaluate({'period_end_values': [1100, 1210],
        'external_flows': [0, 0]}); assert v2['status'] == 'insufficient_evidence'."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100]})
        self.assertEqual(v["status"], "insufficient_evidence")
        v2 = evaluate({"period_end_values": [1100, 1210],
                       "external_flows": [0, 0]})
        self.assertEqual(v2["status"], "insufficient_evidence")

    def test_missing_flows_are_a_gap_never_defaulted(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 1210]}); assert
        v['status'] == 'partial'; set p to v['performance']; assert p['period_returns'] is None; assert
        p['time_weighted_return'] is None; assert p['money_weighted_return_per_period'] is None; assert
        p['value_change'] == '210.000000'."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, 1210]})
        self.assertEqual(v["status"], "partial")
        p = v["performance"]
        self.assertIsNone(p["period_returns"])
        self.assertIsNone(p["time_weighted_return"])
        self.assertIsNone(p["money_weighted_return_per_period"])
        self.assertEqual(p["value_change"], "210.000000")

    def test_misaligned_flows_are_a_gap(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 1210], 'exter…);
        assert v['status'] == 'partial'; assert v['performance']['time_weighted_return'] is None."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, 1210],
                      "external_flows": [0]})
        self.assertEqual(v["status"], "partial")
        self.assertIsNone(v["performance"]["time_weighted_return"])

    def test_invalid_value_entries_excluded_and_counted(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 'bad', 1210, …);
        assert v['status'] == 'partial'; assert v['counts']['periods'] == 2; assert
        v['counts']['invalid_value_entries'] == 2; assert v['performance']['time_weighted_return'] ==
        '0.210000'."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, "bad", 1210, None],
                      "external_flows": [0, 0]})
        self.assertEqual(v["status"], "partial")
        self.assertEqual(v["counts"]["periods"], 2)
        self.assertEqual(v["counts"]["invalid_value_entries"], 2)
        self.assertEqual(
            v["performance"]["time_weighted_return"], "0.210000")

    def test_non_positive_base_period_is_a_gap(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 1210], 'exter…);
        assert v['status'] == 'partial'; assert v['performance']['period_returns'] is None; assert
        any((g.startswith('period 0:') for g in v['gaps'])) is truthy."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, 1210],
                      "external_flows": [-1000, 0]})
        self.assertEqual(v["status"], "partial")
        self.assertIsNone(v["performance"]["period_returns"])
        self.assertTrue(any(g.startswith("period 0:")
                            for g in v["gaps"]))

    def test_irr_without_sign_changing_bracket_is_a_gap(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [900, -5000], 'exter…);
        assert v['status'] == 'partial'; set p to v['performance']; assert p['time_weighted_return'] is
        not None; assert p['money_weighted_return_per_period'] is None; assert p['twr_irr_difference']
        is None."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [900, -5000],
                      "external_flows": [0, -100]})
        self.assertEqual(v["status"], "partial")
        p = v["performance"]
        self.assertIsNotNone(p["time_weighted_return"])
        self.assertIsNone(p["money_weighted_return_per_period"])
        self.assertIsNone(p["twr_irr_difference"])

    def test_benchmark_misalignment_is_a_gap(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['benchmark_returns'] to [0.01];
        compute v = evaluate(manifest); assert v['status'] == 'partial'; assert
        v['benchmark']['aligned'] is falsy; assert v['benchmark']['total_return'] is None."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["benchmark_returns"] = [0.01]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "partial")
        self.assertFalse(v["benchmark"]["aligned"])
        self.assertIsNone(v["benchmark"]["total_return"])

    def test_benchmark_excess_and_periods_ahead(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['benchmark_returns'] to [0.05, 0.05];
        compute v = evaluate(manifest); set b to v['benchmark']; assert b['total_return'] == '0.102500';
        assert b['excess_total_return'] == '0.107500'; assert b['periods_portfolio_ahead'] == 2; assert
        v['status'] == 'complete'."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["benchmark_returns"] = [0.05, 0.05]
        v = evaluate(manifest)
        b = v["benchmark"]
        # Benchmark total = 1.05^2 - 1 = 0.1025; excess = .21-.1025.
        self.assertEqual(b["total_return"], "0.102500")
        self.assertEqual(b["excess_total_return"], "0.107500")
        self.assertEqual(b["periods_portfolio_ahead"], 2)
        self.assertEqual(v["status"], "complete")

    def test_holdings_discrepancy_is_a_finding_not_a_gap(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['holdings'] to [{'id': 'A',
        'quantity': 1, 'price': 1000}]; compute v = evaluate(manifest); assert v['status'] ==
        'complete'; set leg to v['reconciliation']['holdings_vs_declared_value']; assert
        leg['difference'] == '-210.000000'; assert leg['difference_fraction_of_final'] == '-0.173554'."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["holdings"] = [{"id": "A", "quantity": 1,
                                 "price": 1000}]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "complete")
        leg = v["reconciliation"]["holdings_vs_declared_value"]
        self.assertEqual(leg["difference"], "-210.000000")
        self.assertEqual(leg["difference_fraction_of_final"],
                         "-0.173554")

    def test_ledger_discrepancy_is_a_finding_not_a_gap(self):
        """Work from a deep copy of FULL as manifest; set manifest['transactions'] to [{'kind':
        'contribution', 'amount': 700}, {'kind': 'withdrawal', 'amount': 100}]; compute v =
        evaluate(manifest); assert v['status'] == 'complete'; set leg to
        v['reconciliation']['flows_vs_ledger']; assert leg['ledger_net_external_flows'] == '600.000000';
        assert leg['difference'] == '-100.000000'."""
        manifest = copy.deepcopy(FULL)
        manifest["transactions"] = [
            {"kind": "contribution", "amount": 700},
            {"kind": "withdrawal", "amount": 100},
        ]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "complete")
        leg = v["reconciliation"]["flows_vs_ledger"]
        self.assertEqual(leg["ledger_net_external_flows"],
                         "600.000000")
        self.assertEqual(leg["difference"], "-100.000000")

    def test_invalid_holdings_and_transactions_counted(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['holdings'] to [{'id': 'A',
        'quantity': 1, 'price': 1210}, {'id': 'B', 'quantity': 'many', 'price': 1}, …; set
        manifest['transactions'] to [{'kind': 'contribution', 'amount': 10}, {'kind': 'gift', 'amount':
        5}, {'kind': 'withdra…; compute v = evaluate(manifest); assert v['status'] == 'partial'; assert
        v['counts']['holdings'] == 1; assert v['counts']['invalid_holdings'] == 2; assert
        v['counts']['transactions'] == 1; assert v['counts']['invalid_transactions'] == 2."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["holdings"] = [
            {"id": "A", "quantity": 1, "price": 1210},
            {"id": "B", "quantity": "many", "price": 1},
            "not-an-entry",
        ]
        manifest["transactions"] = [
            {"kind": "contribution", "amount": 10},
            {"kind": "gift", "amount": 5},
            {"kind": "withdrawal", "amount": -3},
        ]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "partial")
        self.assertEqual(v["counts"]["holdings"], 1)
        self.assertEqual(v["counts"]["invalid_holdings"], 2)
        self.assertEqual(v["counts"]["transactions"], 1)
        self.assertEqual(v["counts"]["invalid_transactions"], 2)

    def test_declared_returns_reconciliation_exact(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['declared_returns'] to [0.1, 0.09];
        compute v = evaluate(manifest); set leg to v['reconciliation']['declared_vs_computed_returns'];
        assert leg['aligned'] is truthy; assert leg['compared_periods'] == 2; assert leg['differences']
        == ['0.000000', '0.010000']; assert leg['max_abs_difference'] == '0.010000'; assert
        leg['mismatched_periods'] == 1; assert v['status'] == 'complete'."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["declared_returns"] = [0.1, 0.09]
        v = evaluate(manifest)
        leg = v["reconciliation"]["declared_vs_computed_returns"]
        self.assertTrue(leg["aligned"])
        self.assertEqual(leg["compared_periods"], 2)
        self.assertEqual(leg["differences"],
                         ["0.000000", "0.010000"])
        self.assertEqual(leg["max_abs_difference"], "0.010000")
        self.assertEqual(leg["mismatched_periods"], 1)
        self.assertEqual(v["status"], "complete")

    def test_declared_returns_misalignment_is_a_gap(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['declared_returns'] to [0.1]; compute
        v = evaluate(manifest); assert v['status'] == 'partial'; set leg to
        v['reconciliation']['declared_vs_computed_returns']; assert leg['aligned'] is falsy."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["declared_returns"] = [0.1]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "partial")
        leg = v["reconciliation"]["declared_vs_computed_returns"]
        self.assertFalse(leg["aligned"])

    def test_zero_holdings_total_shares_are_gaps(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['holdings'] to [{'id': 'A',
        'quantity': 0, 'price': 100}]; compute v = evaluate(manifest); assert v['status'] == 'partial';
        assert v['holdings']['rows'][0]['share_of_holdings'] is None; assert
        v['holdings']['largest_holding_share'] is None."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["holdings"] = [{"id": "A", "quantity": 0,
                                 "price": 100}]
        v = evaluate(manifest)
        self.assertEqual(v["status"], "partial")
        self.assertIsNone(v["holdings"]["rows"][0]
                          ["share_of_holdings"])
        self.assertIsNone(v["holdings"]["largest_holding_share"])

    def test_methods_are_stated_and_never_mixed(self):
        """Compute v = evaluate(copy.deepcopy(SIMPLE)); assert v['performance']['methods'] ==
        ['time_weighted_return', 'money_weighted_return_per_period']."""
        v = evaluate(copy.deepcopy(SIMPLE))
        self.assertEqual(v["performance"]["methods"],
                         ["time_weighted_return",
                          "money_weighted_return_per_period"])

    def test_fmt_serialization_rule(self):
        """Assert _fmt(0.1234567) == '0.123457'; assert _fmt(-2.5) == '-2.500000'; assert _fmt(0) ==
        '0.000000'; assert _fmt(-1e-07) == '0.000000'; assert _fmt(None) is None."""
        self.assertEqual(_fmt(0.1234567), "0.123457")
        self.assertEqual(_fmt(-2.5), "-2.500000")
        self.assertEqual(_fmt(0), "0.000000")
        self.assertEqual(_fmt(-0.0000001), "0.000000")
        self.assertIsNone(_fmt(None))

    def test_disclaimer_and_stamp(self):
        """Compute v = evaluate(copy.deepcopy(SIMPLE)); assert 'not financial advice' in v['disclaimer'];
        compute text = stamp(v); assert 'STATUS: complete' in text; assert 'user decides' in text."""
        v = evaluate(copy.deepcopy(SIMPLE))
        self.assertIn("not financial advice", v["disclaimer"])
        text = stamp(v)
        self.assertIn("STATUS: complete", text)
        self.assertIn("user decides", text)

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


class MalformedTypeTests(unittest.TestCase):
    """F1 regression (external verification Wave 1): a documented
    field present with the wrong JSON type is rejected with
    ValueError naming the field — never evaluated into a report.
    The first case mirrors the recorded external malformed input.
    List fields are container-validated only: their entries are
    documented counted gaps (see the last two tests), never
    rejections."""

    def test_recorded_malformed_case_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'portfolio': 12345, 'beginning_value': 'one
        thousand', 'period_end…); assert 'portfolio' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"portfolio": 12345,
                      "beginning_value": "one thousand",
                      "period_end_values": "not a list"})
        self.assertIn("portfolio", str(ctx.exception))

    def test_portfolio_as_number_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'portfolio': 12345}); assert 'portfolio' in
        str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"portfolio": 12345})
        self.assertIn("portfolio", str(ctx.exception))

    def test_beginning_value_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'beginning_value': 'one thousand'}); assert
        'beginning_value' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"beginning_value": "one thousand"})
        self.assertIn("beginning_value", str(ctx.exception))

    def test_period_end_values_as_string_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'period_end_values': 'not a list'}); assert
        'period_end_values' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"period_end_values": "not a list"})
        self.assertIn("period_end_values", str(ctx.exception))

    def test_external_flows_as_string_rejected(self):
        """Work from a deep copy of SIMPLE as m; set m['external_flows'] to 'none'; expect ValueError to be
        raised by: call evaluate(m); assert 'external_flows' in str(ctx.exception)."""
        m = copy.deepcopy(SIMPLE)
        m["external_flows"] = "none"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("external_flows", str(ctx.exception))

    def test_benchmark_returns_as_string_rejected(self):
        """Work from a deep copy of SIMPLE as m; set m['benchmark_returns'] to 'up'; expect ValueError to
        be raised by: call evaluate(m); assert 'benchmark_returns' in str(ctx.exception)."""
        m = copy.deepcopy(SIMPLE)
        m["benchmark_returns"] = "up"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("benchmark_returns", str(ctx.exception))

    def test_holdings_as_string_rejected(self):
        """Work from a deep copy of SIMPLE as m; set m['holdings'] to 'none'; expect ValueError to be
        raised by: call evaluate(m); assert 'holdings' in str(ctx.exception)."""
        m = copy.deepcopy(SIMPLE)
        m["holdings"] = "none"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("holdings", str(ctx.exception))

    def test_transactions_as_string_rejected(self):
        """Work from a deep copy of SIMPLE as m; set m['transactions'] to 'none'; expect ValueError to be
        raised by: call evaluate(m); assert 'transactions' in str(ctx.exception)."""
        m = copy.deepcopy(SIMPLE)
        m["transactions"] = "none"
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("transactions", str(ctx.exception))

    def test_benchmark_name_as_number_rejected(self):
        """Work from a deep copy of SIMPLE as m; set m['benchmark_name'] to 12345; expect ValueError to be
        raised by: call evaluate(m); assert 'benchmark_name' in str(ctx.exception)."""
        m = copy.deepcopy(SIMPLE)
        m["benchmark_name"] = 12345
        with self.assertRaises(ValueError) as ctx:
            evaluate(m)
        self.assertIn("benchmark_name", str(ctx.exception))

    def test_null_beginning_value_rejected(self):
        """Expect ValueError to be raised by: call evaluate({'beginning_value': None}); assert
        'beginning_value' in str(ctx.exception)."""
        with self.assertRaises(ValueError) as ctx:
            evaluate({"beginning_value": None})
        self.assertIn("beginning_value", str(ctx.exception))

    def test_non_numeric_value_entries_stay_counted_gaps(self):
        # Documented exception: entries inside period_end_values
        # are counted in counts.invalid_value_entries, NOT errors.
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 'bad', 1210, …);
        assert v['counts']['invalid_value_entries'] == 2."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, "bad", 1210, None],
                      "external_flows": [0, 0]})
        self.assertEqual(v["counts"]["invalid_value_entries"], 2)

    def test_invalid_holding_entries_stay_counted_gaps(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['holdings'] to [{'id': 'B',
        'quantity': 'many', 'price': 1}, 'not-an-entry']; compute v = evaluate(manifest); assert
        v['counts']['invalid_holdings'] == 2."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["holdings"] = [
            {"id": "B", "quantity": "many", "price": 1},
            "not-an-entry",
        ]
        v = evaluate(manifest)
        self.assertEqual(v["counts"]["invalid_holdings"], 2)


class EmptyLedgerTests(unittest.TestCase):
    """F2 regression (external verification Wave 1): a declared
    EMPTY ledger is present evidence, not absence. The first case
    mirrors the recorded external violations input."""

    def test_declared_empty_holdings_are_reconciled(self):
        """Compute v = evaluate({'beginning_value': 1000, 'period_end_values': [1100, 1210], 'exter…);
        assert v['layers']['holdings'] == 'present'; assert v['layers']['reconciliation'] == 'present';
        assert v['holdings']['total_value'] == '0.000000'; assert v['holdings']['holdings_count'] == 0;
        set leg to v['reconciliation']['holdings_vs_declared_value']; assert leg['holdings_total_value']
        == '0.000000'; assert leg['difference'] == '-1210.000000'; assert
        leg['difference_fraction_of_final'] == '-1.000000'; assert v['status'] == 'partial'."""
        v = evaluate({"beginning_value": 1000,
                      "period_end_values": [1100, 1210],
                      "external_flows": [0.0],
                      "holdings": []})
        self.assertEqual(v["layers"]["holdings"], "present")
        self.assertEqual(v["layers"]["reconciliation"], "present")
        self.assertEqual(v["holdings"]["total_value"], "0.000000")
        self.assertEqual(v["holdings"]["holdings_count"], 0)
        leg = v["reconciliation"]["holdings_vs_declared_value"]
        self.assertEqual(leg["holdings_total_value"], "0.000000")
        self.assertEqual(leg["difference"], "-1210.000000")
        self.assertEqual(leg["difference_fraction_of_final"],
                         "-1.000000")
        self.assertEqual(v["status"], "partial")

    def test_absent_holdings_stay_absent(self):
        """Compute v = evaluate(copy.deepcopy(SIMPLE)); assert v['layers']['holdings'] == 'absent'; assert
        v['holdings'] is None; set leg to v['reconciliation']['holdings_vs_declared_value']; assert
        leg['holdings_total_value'] is None; assert leg['difference'] is None."""
        v = evaluate(copy.deepcopy(SIMPLE))
        self.assertEqual(v["layers"]["holdings"], "absent")
        self.assertIsNone(v["holdings"])
        leg = v["reconciliation"]["holdings_vs_declared_value"]
        self.assertIsNone(leg["holdings_total_value"])
        self.assertIsNone(leg["difference"])

    def test_declared_empty_transactions_compute_zero_net(self):
        """Work from a deep copy of SIMPLE as manifest; set manifest['transactions'] to []; compute v =
        evaluate(manifest); assert v['layers']['reconciliation'] == 'present'; set leg to
        v['reconciliation']['flows_vs_ledger']; assert leg['ledger_contributions'] == '0.000000'; assert
        leg['ledger_withdrawals'] == '0.000000'; assert leg['ledger_net_external_flows'] == '0.000000';
        assert leg['difference'] == '0.000000'; assert v['status'] == 'complete'."""
        manifest = copy.deepcopy(SIMPLE)
        manifest["transactions"] = []
        v = evaluate(manifest)
        self.assertEqual(v["layers"]["reconciliation"], "present")
        leg = v["reconciliation"]["flows_vs_ledger"]
        self.assertEqual(leg["ledger_contributions"], "0.000000")
        self.assertEqual(leg["ledger_withdrawals"], "0.000000")
        self.assertEqual(leg["ledger_net_external_flows"], "0.000000")
        self.assertEqual(leg["difference"], "0.000000")
        self.assertEqual(v["status"], "complete")

    def test_absent_transactions_stay_uncomputed(self):
        """Compute v = evaluate(copy.deepcopy(SIMPLE)); set leg to v['reconciliation']['flows_vs_ledger'];
        assert leg['ledger_net_external_flows'] is None; assert leg['difference'] is None."""
        v = evaluate(copy.deepcopy(SIMPLE))
        leg = v["reconciliation"]["flows_vs_ledger"]
        self.assertIsNone(leg["ledger_net_external_flows"])
        self.assertIsNone(leg["difference"])


if __name__ == "__main__":
    unittest.main()
