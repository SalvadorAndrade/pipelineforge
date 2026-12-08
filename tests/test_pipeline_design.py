from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from pipelineforge.cli import main
from pipelineforge.pipeline_design import design_pipeline
from pipelineforge.project_config import empty_config, write_new_config
from pipelineforge.report import html_report


class PipelineDesignTests(unittest.TestCase):
    def make_repo(self, root: Path, *, kind: str = "node") -> Path:
        repo = root / "synthetic"
        repo.mkdir()
        if kind == "node":
            (repo / "package.json").write_text(json.dumps({"name": "sample", "scripts": {"build": "next build", "test": "jest"}, "dependencies": {"next": "^1", "react": "^1"}}), encoding="utf-8")
            (repo / "package-lock.json").write_text("{}", encoding="utf-8")
            (repo / "next.config.js").write_text("// fixture", encoding="utf-8")
            (repo / "next.config.js").write_text("// fixture", encoding="utf-8")
            (repo / "tests").mkdir()
            (repo / "tests" / "sample.test.js").write_text("// synthetic", encoding="utf-8")
        elif kind == "python":
            (repo / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
            (repo / "test_sample.py").write_text("# fixture", encoding="utf-8")
        return repo

    def test_discovery_evidence_and_read_only_node_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = self.make_repo(Path(temp))
            before = {p.relative_to(repo).as_posix(): p.read_bytes() for p in repo.rglob("*") if p.is_file()}
            report = design_pipeline(repo)
            after = {p.relative_to(repo).as_posix(): p.read_bytes() for p in repo.rglob("*") if p.is_file()}
            self.assertEqual(before, after)
            discovery = report["discovery"]
            self.assertIn("node", discovery["stacks"])
            self.assertIn("npm", discovery["package_managers"])
            self.assertIn("nextjs", [x["value"] for x in discovery["framework_evidence"]])
            self.assertEqual(discovery["declared_commands"][0]["status"], "declared_not_executed")
            self.assertFalse(report["write_policy"]["target_code_executed"])
            self.assertIn("REPLACE_WITH_REVIEWED_TEST_COMMAND", report["proposals"]["workflow_yaml"])

    def test_unknown_cost_is_not_zero_and_strategy_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = self.make_repo(Path(temp), kind="python")
            first = design_pipeline(repo, strategy="economy")
            second = design_pipeline(repo, strategy="economy")
            self.assertEqual(first, second)
            self.assertIsNone(first["costs"]["estimated_usd"])
            self.assertIsNone(first["costs"]["actual_usd"])
            self.assertEqual(first["strategies"][0]["budget_viability"], "unknown")

    def test_budget_zero_and_high_assurance_do_not_remove_controls(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = self.make_repo(Path(temp))
            result = design_pipeline(repo, strategy="high-assurance", runs_per_month=100,
                                     minutes_per_job=20, runner="ubuntu-latest", visibility="private",
                                     included_usd=0, monthly_budget_usd=0, criticality="critical")
            self.assertEqual(result["strategies"][0]["budget_viability"], "no")
            self.assertTrue(any(x["id"] == "secret_scan" for x in result["testing_strategy"]))
            self.assertTrue(all(not x["executable_deployment"] for x in result["environment_strategy"]))
            self.assertIn("Never route untrusted pull-request code", result["infrastructure_advisor"]["guardrails"][0])
            self.assertEqual(len([x for x in result["security_controls"] if x["required"]]), 10)

    def test_multiservice_infrastructure_and_declared_environments_are_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo = self.make_repo(root)
            service = repo / "services" / "worker"
            service.mkdir(parents=True)
            (service / "pyproject.toml").write_text("[project]\nname='worker'\n", encoding="utf-8")
            (repo / "pnpm-workspace.yaml").write_text("packages: ['services/*']\n", encoding="utf-8")
            (repo / "Dockerfile").write_text("FROM python:3.12\n", encoding="utf-8")
            (repo / "main.tf").write_text("# infrastructure marker\n", encoding="utf-8")
            cfg = empty_config("high-criticality")
            cfg["infrastructure"].update(cloud_available=False, self_hosted_available=True)
            cfg["environments"] = ["Development", "Staging", "Production"]
            config_path = write_new_config(root / "config.yaml", cfg)
            result = design_pipeline(repo, config_path=config_path)
            self.assertEqual(result["discovery"]["workspace"]["status"], "detected")
            self.assertGreaterEqual(len(result["discovery"]["components"]), 2)
            self.assertEqual(result["infrastructure_advisor"]["options"][1]["status"], "unknown")
            production = next(x for x in result["environment_strategy"] if x["environment"] == "Production")
            self.assertEqual(production["status"], "declared")
            self.assertEqual(production["approval"], "required before production")

    def test_unknown_provider_withholds_github_specific_yaml(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo = self.make_repo(root)
            cfg = empty_config()
            cfg["cicd"]["provider"] = "unverified-provider"
            config_path = write_new_config(root / "config.yaml", cfg)
            result = design_pipeline(repo, config_path=config_path)
            self.assertIsNone(result["proposals"]["workflow_yaml"])
            self.assertEqual(result["proposals"]["yaml_status"], "withheld_provider_not_supported_or_unknown")

    def test_existing_config_and_cli_write_outputs_only_outside_target(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            repo = self.make_repo(temp_path)
            config = empty_config("startup")
            config["project"]["stack"] = ["node"]
            config["criticality"] = "medium"
            config["budget"].update(monthly_ci_cd=0, currency="USD")
            config_path = write_new_config(temp_path / "config.yaml", config)
            json_path, html_path = temp_path / "design.json", temp_path / "design.html"
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["design", str(repo), "--config", str(config_path), "--strategy", "balanced",
                             "--json-out", str(json_path), "--html-out", str(html_path)])
            self.assertEqual(code, 0)
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(report["project_configuration"]["compatibility"], "supported S004 schema")
            self.assertIn("Pipeline architecture plan", html_path.read_text(encoding="utf-8"))
            self.assertFalse(report["write_policy"]["target_repository_modified"])

    def test_html_output_escapes_repository_controlled_markup(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = self.make_repo(Path(temp))
            (repo / "<img src=x>").write_text("safe", encoding="utf-8")
            report = design_pipeline(repo)
            report["target"]["name"] = "<img src=x>"
            rendered = html_report(report)
            self.assertNotIn("<img src=x>", rendered)
            self.assertIn("\\u003cimg", rendered)


if __name__ == "__main__":
    unittest.main()
