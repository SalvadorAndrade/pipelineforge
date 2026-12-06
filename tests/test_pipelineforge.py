from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pipelineforge.analysis import analyze
from pipelineforge.cli import main
from pipelineforge.costs import hosted_cost, self_hosted_cost
from pipelineforge.report import html_report
from pipelineforge.safety import sanitize
from pipelineforge.yamlio import parse_workflow


REPO = Path(__file__).resolve().parents[1]
FIXTURE = REPO / "examples" / "sample-repository"


class YamlAndRulesTests(unittest.TestCase):
    def test_safe_parse_rejects_duplicate_keys_and_python_object_tags(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ci.yml"
            path.write_text("jobs:\n  test: {}\n  test: {}\n")
            self.assertIsNone(parse_workflow(path)[0])
            path.write_text("!!python/object/apply:os.system ['echo unsafe']\n")
            self.assertIsNone(parse_workflow(path)[0])
            path.write_text("loop: &loop [*loop]\n")
            self.assertIsNone(parse_workflow(path)[0])

    def test_audit_detects_priority_rules_with_evidence(self):
        inv = analyze(FIXTURE)
        rules = {item["rule"] for item in inv["findings"]}
        self.assertTrue({"duplicate-trigger", "missing-concurrency", "missing-timeout", "cache-absent", "artifact-retention", "permissions-implicit", "unpinned-action", "pull-request-target", "self-hosted-untrusted-pr", "untrusted-expression-shell", "permissions-write-all"}.issubset(rules))
        ids = [item["id"] for item in inv["findings"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(item["evidence"] and item["confidence"] and item["impact"] and item["recommendation"] and item["tradeoffs"] for item in inv["findings"]))


class CostTests(unittest.TestCase):
    def test_hosted_cost_rounds_per_job_and_keeps_private_quota_unknown(self):
        result = hosted_cost(100, 2.2, "ubuntu-latest", "private", jobs_per_run=2)
        self.assertEqual(result["billable_minutes_per_job"], 3)
        self.assertEqual(result["total_billable_minutes_estimated"], 600)
        self.assertIsNone(result["billable_after_included_usd"])

    def test_public_standard_runner_is_free_and_missing_inputs_stay_unknown(self):
        result = hosted_cost(100, 2, "ubuntu-latest", "public")
        self.assertEqual(result["billable_after_included_usd"], 0.0)
        self.assertEqual(hosted_cost(None, None, None, None)["status"], "unknown")

    def test_storage_and_developer_wait_use_only_supplied_rates(self):
        result = hosted_cost(10, 2, "ubuntu-latest", "public", storage_gb_month=4,
                             storage_usd_per_gb_month=.05, developer_wait_hours=2,
                             developer_hourly_rate_usd=50)
        self.assertEqual(result["storage_estimated_usd"], .2)
        self.assertEqual(result["developer_wait_estimated_usd"], 100)
        self.assertEqual(result["estimated_full_monthly_total_usd"], 100.2)

    def test_self_hosted_counts_declared_ops_and_returns_unknown_without_inputs(self):
        self.assertEqual(self_hosted_cost()["status"], "unknown")
        result = self_hosted_cost(20, 30, .2, 2, 40, 1)
        self.assertEqual(result["estimated_monthly_usd"], 146.0)


class OutputSafetyTests(unittest.TestCase):
    def test_html_escapes_script_boundary_and_dashboard_has_local_simulator(self):
        data = analyze(FIXTURE)
        html = html_report(data)
        self.assertIn("\\u003c/script\\u003e", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("budget simulator", html.lower())
        self.assertNotIn("https://fonts.googleapis.com", html)

    def test_target_is_read_only_and_report_omits_absolute_path(self):
        before = {p: p.read_bytes() for p in FIXTURE.rglob("*") if p.is_file()}
        data = analyze(FIXTURE)
        after = {p: p.read_bytes() for p in FIXTURE.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(data["write_policy"]["target_repository_modified"])
        self.assertNotIn("repository_path", data["target"])

    def test_secret_shaped_text_is_redacted(self):
        text = sanitize("key=ghp_abcdefghijklmnopqrstuvwxyz0123456789")
        self.assertNotIn("ghp_", text)

    def test_cli_refuses_outputs_inside_target(self):
        code = main(["analyze", str(FIXTURE), "--json-out", str(FIXTURE / "report.json")])
        self.assertEqual(code, 2)
        self.assertFalse((FIXTURE / "report.json").exists())


if __name__ == "__main__":
    unittest.main()
