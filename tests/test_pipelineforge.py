from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import yaml

from pipelineforge.analysis import analyze
from pipelineforge.cli import main, parser
from pipelineforge.costs import hosted_cost, self_hosted_cost
from pipelineforge.report import html_report
from pipelineforge.safety import sanitize
from pipelineforge import management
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


class DistributionManagementTests(unittest.TestCase):
    def test_skill_install_is_idempotent_and_uninstall_is_selective(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            home.mkdir()
            with patch.object(management.Path, "home", return_value=home), \
                 patch.object(management, "_user_config", return_value=home / ".config" / "pipelineforge"), \
                 patch.object(management, "_skill_source", return_value=REPO / "skills" / "pipelineforge" / "SKILL.md"):
                first = management.install_skills("user", ["codex", "claude"])
                second = management.install_skills("user", ["codex", "claude"])
                self.assertEqual(first["sha256"], second["sha256"])
                self.assertEqual(len(list(home.rglob("SKILL.md"))), 2)
                management.uninstall_skills("user", ["codex"])
                self.assertFalse((home / ".agents" / "skills" / "pipelineforge" / "SKILL.md").exists())
                self.assertTrue((home / ".claude" / "skills" / "pipelineforge" / "SKILL.md").is_file())

    def test_project_install_refuses_symlinked_skill_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"
            outside = Path(temp) / "outside"
            root.mkdir()
            outside.mkdir()
            (root / ".agents").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                management.install_skills("project", ["codex"], root)
            self.assertEqual(list(outside.iterdir()), [])

    def test_uninstall_refuses_modified_managed_skill(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            home.mkdir()
            target = home / ".agents" / "skills" / "pipelineforge" / "SKILL.md"
            with patch.object(management.Path, "home", return_value=home), \
                 patch.object(management, "_user_config", return_value=home / ".config" / "pipelineforge"), \
                 patch.object(management, "_skill_source", return_value=REPO / "skills" / "pipelineforge" / "SKILL.md"):
                management.install_skills("user", ["codex"])
                target.write_text("user modification\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    management.uninstall_skills("user", ["codex"])
                self.assertTrue(target.exists())

    def test_upgrade_requires_digest_and_pipelineforge_wheel_identity(self):
        from unittest.mock import patch
        import hashlib
        import zipfile

        with tempfile.TemporaryDirectory() as temp:
            wheel = Path(temp) / "pipelineforge-0.2.0-py3-none-any.whl"
            metadata = "Metadata-Version: 2.1\nName: pipelineforge\nVersion: 0.2.0\n"
            with zipfile.ZipFile(wheel, "w") as archive:
                archive.writestr("pipelineforge-0.2.0.dist-info/METADATA", metadata)
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            with patch.object(management.shutil, "which", return_value="/usr/bin/pipx"), \
                 patch.object(management.subprocess, "run") as run, \
                 patch.object(management, "_pipx_for_this_installation", return_value="/usr/bin/pipx"):
                run.return_value.returncode = 0
                run.return_value.stderr = ""
                result = management.upgrade_verified_wheel(wheel, digest)
                self.assertEqual(result["status"], "upgraded")
                run.assert_called_once()
                with self.assertRaises(ValueError):
                    management.upgrade_verified_wheel(wheel, "0" * 64)

    def test_update_check_is_opt_in_and_stable_release_comparison_is_bounded(self):
        from unittest.mock import patch
        import io
        from contextlib import redirect_stdout
        from pipelineforge.management import _latest_release

        with patch.object(management.urllib.request, "urlopen") as urlopen:
            with redirect_stdout(io.StringIO()):
                code, report = management.doctor(as_json=True)
            self.assertIn(report["status"], {"ok", "needs_attention"})
            urlopen.assert_not_called()
            def response(*args, **kwargs):
                return io.BytesIO(b'{"tag_name":"v0.2.0"}')
            urlopen.side_effect = lambda *args, **kwargs: response()
            self.assertEqual(_latest_release("0.1.0")["status"], "update_available")
            self.assertEqual(_latest_release("0.2.0.dev0")["status"], "unknown")

    def test_cli_uninstall_fails_closed_outside_its_pipx_environment(self):
        from unittest.mock import patch

        with patch.object(management.shutil, "which", return_value="/usr/bin/pipx"), \
             patch.object(management.subprocess, "run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "/tmp/pipx\n"
            self.assertNotEqual(main(["uninstall", "--component", "cli"]), 0)
            self.assertEqual(run.call_count, 1)  # queried pipx path; never uninstalled another copy

    def test_doctor_rejects_untrusted_manifest_paths_without_reading_them(self):
        from unittest.mock import patch
        import json
        import io
        from contextlib import redirect_stdout

        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            config = home / ".config" / "pipelineforge"
            config.mkdir(parents=True)
            (config / "managed-skills.json").write_text(json.dumps({
                "schema_version": 1,
                "managed_skills": {
                    "/etc/passwd": {"host": "codex", "scope": "user", "sha256": "a" * 64}
                },
            }))
            with patch.object(management.Path, "home", return_value=home), \
                 patch.object(management, "_user_config", return_value=config), \
                 redirect_stdout(io.StringIO()) as output:
                management.doctor(as_json=True)
                report = output.getvalue()
            self.assertIn('"status": "error"', report)

    def test_cli_help_documents_management_commands(self):
        help_text = parser().format_help()
        for command in ("doctor", "install-skill", "upgrade", "uninstall"):
            self.assertIn(command, help_text)

    def test_canonical_skill_has_valid_activation_metadata_and_read_only_boundaries(self):
        text = (REPO / "skills" / "pipelineforge" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        _, frontmatter, body = text.split("---", 2)
        metadata = yaml.safe_load(frontmatter)
        self.assertEqual(metadata["name"], "pipelineforge")
        self.assertIn("local repository", metadata["description"])
        self.assertIn("Never edit the analyzed repository", body)
        self.assertIn("Example requests", body)

    def test_project_scope_cannot_remove_user_cli(self):
        self.assertEqual(main(["uninstall", "--component", "both", "--scope", "project"]), 2)

    def test_transactional_upgrade_requires_pipx_1193_and_correct_environment(self):
        from unittest.mock import patch
        from types import SimpleNamespace

        with patch.object(management.shutil, "which", return_value="/usr/bin/pipx"), \
             patch.object(management.subprocess, "run", side_effect=[
                 SimpleNamespace(returncode=0, stdout="1.19.3\n"),
                 SimpleNamespace(returncode=0, stdout="/tmp/pipx\n"),
             ]), \
             patch.object(management.sys, "prefix", "/tmp/pipx/venvs/pipelineforge"):
            self.assertEqual(management._pipx_for_this_installation(require_transactional_upgrade=True), "/usr/bin/pipx")
        with patch.object(management.shutil, "which", return_value="/usr/bin/pipx"), \
             patch.object(management.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout="1.19.2\n")):
            with self.assertRaisesRegex(RuntimeError, "1.19.3"):
                management._pipx_for_this_installation(require_transactional_upgrade=True)


if __name__ == "__main__":
    unittest.main()
