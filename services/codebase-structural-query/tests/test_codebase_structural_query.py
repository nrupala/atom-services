import copy
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "src")
)
from codebase_structural_query import evaluate, stamp  # noqa: E402

GRAPH = {
    "nodes": [
        {"id": "api", "kind": "module"},
        {"id": "auth", "kind": "function"},
        {"id": "db", "kind": "module"},
        {"id": "handler", "kind": "function"},
        {"id": "orphan", "kind": "function"},
        {"id": "token", "kind": "function"},
    ],
    "edges": [
        {"from": "api", "to": "handler", "kind": "calls"},
        {"from": "handler", "to": "auth", "kind": "calls"},
        {"from": "handler", "to": "db", "kind": "references"},
        {"from": "auth", "to": "token", "kind": "calls"},
        {"from": "token", "to": "auth", "kind": "references"},
    ],
}


def _query(intent, **kw):
    """Set manifest to a dict with keys graph, query; call manifest['query'].update(kw); return manifest."""
    manifest = {"graph": copy.deepcopy(GRAPH),
                "query": {"intent": intent}}
    manifest["query"].update(kw)
    return manifest


class QueryTests(unittest.TestCase):
    def test_descendants_follow_edge_direction(self):
        """Compute v = evaluate(_query('descendants', target='api')); assert v['status'] == 'ok'; assert
        v['counts']['total'] == 4; assert v['nodes'] == []."""
        v = evaluate(_query("descendants", target="api"))
        self.assertEqual(v["status"], "ok")
        self.assertEqual(v["counts"]["total"], 4)
        self.assertEqual(v["nodes"], [])  # aggregate-first by default

    def test_descendants_expanded_lists_sorted_nodes(self):
        """Compute v = evaluate(_query('descendants', target='api', expand=True)); assert v['nodes'] ==
        ['auth', 'db', 'handler', 'token']."""
        v = evaluate(_query("descendants", target="api", expand=True))
        self.assertEqual(v["nodes"], ["auth", "db", "handler", "token"])

    def test_ancestors_are_upstream_only(self):
        """Compute v = evaluate(_query('ancestors', target='token', expand=True)); assert v['nodes'] ==
        ['api', 'auth', 'handler']."""
        v = evaluate(_query("ancestors", target="token", expand=True))
        self.assertEqual(v["nodes"], ["api", "auth", "handler"])

    def test_blast_radius_is_upstream_plus_downstream(self):
        """Compute v = evaluate(_query('blast_radius', target='auth', expand=True)); assert v['nodes'] ==
        ['api', 'handler', 'token']."""
        v = evaluate(_query("blast_radius", target="auth", expand=True))
        self.assertEqual(v["nodes"], ["api", "handler", "token"])

    def test_cycle_does_not_loop_or_include_target(self):
        """Compute v = evaluate(_query('descendants', target='auth', expand=True)); assert v['nodes'] ==
        ['token']."""
        v = evaluate(_query("descendants", target="auth", expand=True))
        self.assertEqual(v["nodes"], ["token"])

    def test_path_returns_typed_hops(self):
        """Compute v = evaluate(_query('path', target='api', target_b='token')); assert v['status'] ==
        'ok'; assert v['hops'] == [{'from': 'api', 'to': 'handler', 'kind': 'calls'}, {'from':
        'handler', 'to': 'auth', 'ki…."""
        v = evaluate(_query("path", target="api", target_b="token"))
        self.assertEqual(v["status"], "ok")
        self.assertEqual(
            v["hops"],
            [{"from": "api", "to": "handler", "kind": "calls"},
             {"from": "handler", "to": "auth", "kind": "calls"},
             {"from": "auth", "to": "token", "kind": "calls"}])

    def test_path_to_self_is_zero_hops(self):
        """Compute v = evaluate(_query('path', target='api', target_b='api')); assert v['status'] == 'ok';
        assert v['hops'] == []."""
        v = evaluate(_query("path", target="api", target_b="api"))
        self.assertEqual(v["status"], "ok")
        self.assertEqual(v["hops"], [])

    def test_no_path_status(self):
        """Compute v = evaluate(_query('path', target='api', target_b='orphan')); assert v['status'] ==
        'no_path'."""
        v = evaluate(_query("path", target="api", target_b="orphan"))
        self.assertEqual(v["status"], "no_path")

    def test_unknown_target_is_not_found(self):
        """Compute v = evaluate(_query('descendants', target='ghost')); assert v['status'] == 'not_found'."""
        v = evaluate(_query("descendants", target="ghost"))
        self.assertEqual(v["status"], "not_found")

    def test_stats_counts_by_kind(self):
        """Compute v = evaluate(_query('stats')); assert v['counts']['total'] == 6; assert
        v['counts']['by_kind'] == {'function': 4, 'module': 2}; assert v['counts']['edges_total'] == 5;
        assert v['counts']['edges_by_kind'] == {'calls': 3, 'references': 2}."""
        v = evaluate(_query("stats"))
        self.assertEqual(v["counts"]["total"], 6)
        self.assertEqual(v["counts"]["by_kind"],
                         {"function": 4, "module": 2})
        self.assertEqual(v["counts"]["edges_total"], 5)
        self.assertEqual(v["counts"]["edges_by_kind"],
                         {"calls": 3, "references": 2})

    def test_snapshot_is_canonically_sorted(self):
        """Compute v = evaluate(_query('snapshot')); set ids to [n['id'] for n in v['snapshot']['nodes']];
        assert ids == sorted(ids); assert len(v['snapshot']['edges']) == 5."""
        v = evaluate(_query("snapshot"))
        ids = [n["id"] for n in v["snapshot"]["nodes"]]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(v["snapshot"]["edges"]), 5)

    def test_stale_index_is_never_answered_from(self):
        """Compute m = _query('descendants'); set m['index'] to a dict with keys stale; compute v =
        evaluate(m); assert v['status'] == 'stale_index'; assert v['counts']['total'] == 0."""
        m = _query("descendants", target="api")
        m["index"] = {"stale": True}
        v = evaluate(m)
        self.assertEqual(v["status"], "stale_index")
        self.assertEqual(v["counts"]["total"], 0)

    def test_duplicate_edges_and_nodes_deduped(self):
        """Compute m = _query('stats'); call m['graph']['edges'].append({'from': 'api', 'to': 'handler',
        'kind': 'calls'}); call m['graph']['nodes'].append({'id': 'api', 'kind': 'file'}); compute v =
        evaluate(m); assert v['counts']['edges_total'] == 5; assert v['counts']['by_kind']['module'] ==
        2."""
        m = _query("stats")
        m["graph"]["edges"].append(
            {"from": "api", "to": "handler", "kind": "calls"})
        m["graph"]["nodes"].append({"id": "api", "kind": "file"})
        v = evaluate(m)
        self.assertEqual(v["counts"]["edges_total"], 5)
        self.assertEqual(v["counts"]["by_kind"]["module"], 2)

    def test_edges_to_unknown_nodes_are_dropped(self):
        """Compute m = _query('stats'); call m['graph']['edges'].append({'from': 'api', 'to': 'ghost',
        'kind': 'calls'}); compute v = evaluate(m); assert v['counts']['edges_total'] == 5."""
        m = _query("stats")
        m["graph"]["edges"].append(
            {"from": "api", "to": "ghost", "kind": "calls"})
        v = evaluate(m)
        self.assertEqual(v["counts"]["edges_total"], 5)

    def test_unknown_intent_rejected(self):
        """Expect ValueError to be raised by: call evaluate(_query('editorialize', target='api'))."""
        with self.assertRaises(ValueError):
            evaluate(_query("editorialize", target="api"))

    def test_stamp_names_the_status(self):
        """Compute v = evaluate(_query('stats')); assert 'STATUS: ok' in stamp(v)."""
        v = evaluate(_query("stats"))
        self.assertIn("STATUS: ok", stamp(v))

    def test_non_object_manifest_rejected(self):
        """Expect TypeError to be raised by: call evaluate(['not', 'a', 'manifest'])."""
        with self.assertRaises(TypeError):
            evaluate(["not", "a", "manifest"])


if __name__ == "__main__":
    unittest.main()
