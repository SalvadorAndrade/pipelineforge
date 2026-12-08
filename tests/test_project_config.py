from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from pipelineforge.cli import main
from pipelineforge.management import doctor
from pipelineforge.project_config import (
    empty_config, effective_inputs, load_config, profile_suggestions,
    validate_config, write_new_config,
)


class ProjectConfigTests(unittest.TestCase):
    def test_template_keeps_unknown_zero_false_and_empty_distinct(self):
        config = empty_config("startup")
        self.assertIsNone(config["budget"]["monthly_ci_cd"])
        config["budget"].update(monthly_ci_cd=0, currency="USD")
        config["infrastructure"].update(cloud_available=False, self_hosted_available=False)
        config["project"]["stack"] = []
        config["testing"]["strategies"] = []
        self.assertEqual(validate_config(config), [])
        resolved, sources = effective_inputs(config, {"runs_per_month": None, "criticality": None, "monthly_budget_usd": None})
        self.assertEqual(resolved["monthly_budget_usd"], 0)
        self.assertEqual(sources["monthly_budget_usd"], "project_config")
        self.assertEqual(config["cicd"]["runs_per_month"], None)
        self.assertIs(config["infrastructure"]["cloud_available"], False)

    def test_profile_suggestions_do_not_fill_project_values(self):
        for profile in ("personal-open-source", "startup", "small-business", "enterprise", "high-criticality", "custom"):
            config = empty_config(profile)
            suggestions = profile_suggestions(profile)
            self.assertTrue(suggestions["guidance"])
            self.assertIsNone(config["criticality"])
            self.assertIsNone(config["budget"]["monthly_ci_cd"])
            self.assertIsNone(config["infrastructure"]["cloud_available"])

    def test_schema_rejects_unknown_keys_secrets_and_bad_types(self):
        config = empty_config()
        config["project"]["owner_token"] = "not-a-real-token"
        config["budget"]["monthly_ci_cd"] = "0"
        errors = validate_config(config)
        self.assertTrue(any("unknown keys" in item for item in errors))
        self.assertTrue(any("monthly_ci_cd" in item for item in errors))
        config = empty_config()
        config["security"]["requirements"] = ["token: ghp_" + "a" * 30]
        self.assertTrue(any("secret-like" in item for item in validate_config(config)))

    def test_init_is_non_overwriting_and_emits_advisory_profile(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "pipelineforge.yaml"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["init", "--profile", "startup", "--non-interactive", "--output", str(target)]), 0)
            data = load_config(target)
            result = json.loads(output.getvalue())
            self.assertEqual(data["profile"], "startup")
            self.assertIsNone(data["budget"]["monthly_ci_cd"])
            self.assertFalse(result["suggestions_applied"])
            original = target.read_bytes()
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["init", "--output", str(target), "--non-interactive"]), 2)
            self.assertEqual(target.read_bytes(), original)

    def test_interactive_init_accepts_unknown_and_explicit_zero_and_false(self):
        answers = iter(["", "[]", "0", "", "0", "USD", "", "", "", "n", "n", "[]", "[]", "[]", "[]", "[]", "[]", "[]"])
        from pipelineforge.project_config import interactive_config
        config = interactive_config("custom", input_fn=lambda _prompt: next(answers), output_fn=lambda _message: None)
        self.assertIsNone(config["project"]["identity"])
        self.assertEqual(config["project"]["stack"], [])
        self.assertEqual(config["team"]["size"], 0)
        self.assertEqual(config["budget"]["monthly_ci_cd"], 0.0)
        self.assertIs(config["infrastructure"]["cloud_available"], False)
        self.assertEqual(validate_config(config), [])

    def test_currency_unknown_or_non_usd_budget_does_not_enter_usd_engine(self):
        config = empty_config()
        config["budget"].update(monthly_ci_cd=500, currency="EUR")
        resolved, sources = effective_inputs(config, {"runs_per_month": None, "criticality": None, "monthly_budget_usd": None})
        self.assertIsNone(resolved["monthly_budget_usd"])
        self.assertEqual(sources["monthly_budget_usd"], "project_config_currency_unmapped")
        resolved, sources = effective_inputs(config, {"runs_per_month": None, "criticality": None, "monthly_budget_usd": 0})
        self.assertEqual(resolved["monthly_budget_usd"], 0)
        self.assertEqual(sources["monthly_budget_usd"], "cli")

    def test_cli_config_validate_show_and_doctor(self):
        with tempfile.TemporaryDirectory() as temp:
            path = write_new_config(Path(temp) / "pipelineforge.yaml", empty_config("enterprise"))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["config", "validate", "--file", str(path)]), 0)
            self.assertEqual(json.loads(output.getvalue())["status"], "valid")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["config", "show", "--file", str(path), "--json"]), 0)
            shown = json.loads(output.getvalue())
            self.assertEqual(shown["config"]["profile"], "enterprise")
            self.assertFalse(shown["suggestions_applied"])
            with contextlib.redirect_stdout(io.StringIO()):
                report = doctor(as_json=True, config_file=path)[1]
            self.assertIn({"check": "project_config", "status": "ok", "detail": f"valid schema v1: {path}"}, report["checks"])

    def test_propose_uses_config_and_writes_only_outside_target(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "sample"
            root.mkdir()
            (root / "README.md").write_text("synthetic", encoding="utf-8")
            config = empty_config("custom")
            config["project"]["stack"] = ["python"]
            config["testing"]["strategies"] = []
            cfg = write_new_config(Path(temp) / "config.yaml", config)
            before = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            proposal = Path(temp) / "proposal.yml"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["propose", str(root), "--config", str(cfg), "--output", str(proposal)]), 0)
            self.assertIn("actions/setup-python@", proposal.read_text(encoding="utf-8"))
            self.assertNotIn("Run tests", proposal.read_text(encoding="utf-8"))
            self.assertEqual({p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)
            self.assertFalse(json.loads(output.getvalue())["target_repository_modified"])

    def test_analyze_uses_explicit_config_with_cli_precedence_and_no_target_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "sample"
            root.mkdir()
            (root / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
            config = empty_config("startup")
            config["project"]["stack"] = ["python"]
            config["cicd"]["runs_per_month"] = 10
            config["budget"].update(monthly_ci_cd=75, currency="USD")
            config["criticality"] = "medium"
            cfg = write_new_config(Path(temp) / "config.yaml", config)
            before = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["analyze", str(root), "--config", str(cfg), "--runs-per-month", "0", "--json-out", str(Path(temp) / "report.json")]), 0)
            report = json.loads((Path(temp) / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["project_configuration"]["input_sources"]["runs_per_month"], "cli")
            self.assertFalse(report["project_configuration"]["profile_suggestions_applied"])
            self.assertEqual({p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)

    def test_config_reader_rejects_yaml_tags_and_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            malicious = root / "bad.yaml"
            malicious.write_text("!!python/object/apply:os.system ['touch /tmp/nope']\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid YAML"):
                load_config(malicious)
            link = root / "link.yaml"
            link.symlink_to(malicious)
            with self.assertRaisesRegex(ValueError, "symlink"):
                load_config(link)

    def test_validator_handles_cyclic_yaml_alias_shapes(self):
        config = empty_config()
        recursive = []
        recursive.append(recursive)
        config["project"]["stack"] = recursive
        errors = validate_config(config)
        self.assertTrue(any("project.stack" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
