from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pcb_workflow.py"
SPEC = importlib.util.spec_from_file_location("pcb_workflow", SCRIPT)
assert SPEC and SPEC.loader
workflow = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = workflow
SPEC.loader.exec_module(workflow)


class WorkflowTests(unittest.TestCase):
    def make_repo(self, root: Path) -> Path:
        design = root / "Designs" / "Example"
        design.mkdir(parents=True)
        for name in (
            "Example.kicad_pro",
            "Example.kicad_sch",
            "Example.kicad_pcb",
            "README.md",
            "VALIDATION.md",
        ):
            (design / name).write_text(f"fixture {name}\n", encoding="utf-8")
        scripts = root / "tools" / "pcbflow" / "kicad" / "scripts"
        scripts.mkdir(parents=True)
        (scripts / "manage_manufacturing_outputs.py").write_text("# fixture\n")
        governance = (
            root / "tools" / "pcbflow" / "repository"
            / "scripts"
        )
        governance.mkdir(parents=True)
        (governance / "check_repository_growth.py").write_text("# fixture\n")
        return design

    def test_discovers_design_and_builds_release_plan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repo(root)
            designs = workflow.discover_designs(root)
            phases = workflow.phase_plan(root, "release-ready", apply=False, designs=designs)
            self.assertEqual([path.name for path in designs], ["Example"])
            self.assertEqual(
                [phase.name for phase in phases],
                ["design-contract", "design-check", "manufacturing-audit", "diff-check", "repository-growth"],
            )
            self.assertIn("--design", phases[1].command)
            self.assertIn("Example", phases[1].command)

    def test_grouped_selection_propagates_to_saved_file_engines(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            grouped = root / 'Designs/Project/Example'
            grouped.parent.mkdir()
            design.rename(grouped)
            designs = workflow.discover_designs(root, ['Project/Example'])
            self.assertEqual(designs, [grouped])
            phases = workflow.phase_plan(root, 'release-ready', False, designs)
            self.assertIn('Project/Example', phases[1].command)

    def test_same_version_name_has_independent_review_and_cache_identity(self):
        root = Path('/repo')
        designs = [root / 'Designs/A/V1', root / 'Designs/B/V1']
        phases = workflow.phase_plan(root, 'pcb-review', False, designs)
        self.assertNotEqual(phases[1].name, phases[2].name)
        self.assertNotEqual(workflow.cache_key(phases[1], [designs[0]]),
                            workflow.cache_key(phases[1], [designs[1]]))

    def test_schematic_goal_builds_route_and_validation_phases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            (design / "schematic_topology.json").write_text("{}\n", encoding="utf-8")
            phases = workflow.phase_plan(root, "schematic-validate", False, [design])
            self.assertEqual(
                [phase.name for phase in phases],
                [
                    "design-contract",
                    "schematic-route-plan-Example",
                    "schematic-validation-Example",
                ],
            )
            self.assertFalse(any(phase.cacheable for phase in phases[1:]))

    def test_explicit_schematic_goal_rejects_design_without_topology(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            with self.assertRaisesRegex(ValueError, "requires schematic_topology.json"):
                workflow.topology_designs([design], explicitly_selected=True)

    def test_refresh_requires_explicit_apply(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            with self.assertRaisesRegex(ValueError, "pass --apply"):
                workflow.execute(root, "manufacturing-refresh", [design], False, False)

    def test_cache_skips_unchanged_success_and_invalidates_on_change(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            phase = workflow.Phase("design-contract", cacheable=True)
            first = workflow.fingerprint(root, [design], phase)
            cache_path = root / ".work" / "pcb-workflow" / "cache.json"
            key = workflow.cache_key(phase, [design])
            workflow.write_cache(cache_path, {key: first})
            self.assertEqual(workflow.read_cache(cache_path)[key], first)
            (design / "README.md").write_text("changed\n", encoding="utf-8")
            self.assertNotEqual(first, workflow.fingerprint(root, [design], phase))

    def test_cache_keys_are_isolated_by_design_scope(self) -> None:
        phase = workflow.Phase("manufacturing-audit", cacheable=True)
        alpha = Path("Designs/Alpha")
        beta = Path("Designs/Beta")
        self.assertNotEqual(
            workflow.cache_key(phase, [alpha]),
            workflow.cache_key(phase, [alpha, beta]),
        )

    def test_run_history_is_bounded_without_touching_live_process(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            runs = Path(directory)
            for index in range(6):
                (runs / f"20260918-00000{index}-99999{index}").mkdir()
            live = runs / f"20000101-000000-{os.getpid()}"
            live.mkdir()
            workflow.prune_run_history(runs, keep=2)
            remaining = {path.name for path in runs.iterdir()}
            self.assertIn(live.name, remaining)
            self.assertEqual(len(remaining), 3)

    def test_failure_classification_is_narrow_and_actionable(self) -> None:
        failure_class, action = workflow.classify_failure(134, "", "")
        self.assertEqual(failure_class, "execution-environment")
        self.assertIn("permitted execution context", action)
        self.assertEqual(
            workflow.classify_failure(1, "", "No KiCad IPC socket found")[0],
            "ipc-unavailable",
        )
        self.assertEqual(
            workflow.classify_failure(1, "", "DRC violation detected")[0],
            "validation",
        )
        self.assertEqual(
            workflow.classify_failure(
                1, "", "command failed: /Applications/KiCad/kicad-cli pcb drc | no diagnostic output",
            )[0],
            "execution-environment",
        )
        self.assertEqual(
            workflow.classify_failure(1, "", "operation not permitted while running pcb drc")[0],
            "execution-environment",
        )
        self.assertEqual(
            workflow.classify_failure(1, "", "DRC violation on net SENSOR_NOT_FOUND")[0],
            "validation",
        )

    @mock.patch.object(workflow.subprocess, "run")
    def test_empty_abort_has_compact_failure_signature(self, run: mock.Mock) -> None:
        run.return_value = mock.Mock(returncode=-6, stdout="", stderr="")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outcome = workflow.run_phase(
                workflow.Phase("drc", ("kicad-cli", "pcb", "drc")),
                root,
                root / "phase.log",
            )
        self.assertEqual(outcome["failure_class"], "execution-environment")
        self.assertEqual(outcome["error"], "kicad-cli aborted without diagnostic output")

    def test_manufacturing_fingerprint_ignores_unrelated_docs_but_tracks_board(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            phase = workflow.Phase("manufacturing-audit", cacheable=True)
            first = workflow.fingerprint(root, [design], phase)
            (root / "README.md").write_text("unrelated\n", encoding="utf-8")
            self.assertEqual(first, workflow.fingerprint(root, [design], phase))
            (design / "Example.kicad_pcb").write_text("changed\n", encoding="utf-8")
            self.assertNotEqual(first, workflow.fingerprint(root, [design], phase))

    def test_manufacturing_cache_ignores_benchmark_but_tracks_validator(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            scripts = root / "tools" / "pcbflow" / "kicad" / "scripts"
            for name in workflow.MANUFACTURING_AUDIT_SCRIPTS:
                (scripts / name).write_text(f"# {name}\n", encoding="utf-8")
            benchmark = scripts / "benchmark_pcb_workflow.py"
            benchmark.write_text("# baseline\n", encoding="utf-8")
            phase = workflow.Phase("manufacturing-audit", cacheable=True)
            first = workflow.fingerprint(root, [design], phase)
            benchmark.write_text("# unrelated benchmark change\n", encoding="utf-8")
            self.assertEqual(first, workflow.fingerprint(root, [design], phase))
            (scripts / "validate_circuitpro_u4_package.py").write_text(
                "# validator changed\n", encoding="utf-8",
            )
            self.assertNotEqual(first, workflow.fingerprint(root, [design], phase))

    @mock.patch.object(workflow.shutil, "which")
    def test_manufacturing_cache_tracks_kicad_executable(self, which: mock.Mock) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            cli = root / "kicad-cli"
            cli.write_text("version one\n", encoding="utf-8")
            which.return_value = str(cli)
            phase = workflow.Phase("manufacturing-audit", cacheable=True)
            first = workflow.fingerprint(root, [design], phase)
            cli.write_text("version two is different\n", encoding="utf-8")
            self.assertNotEqual(first, workflow.fingerprint(root, [design], phase))

    @mock.patch.object(workflow, "run_phase")
    def test_failed_phase_is_not_cached(self, run: mock.Mock) -> None:
        run.return_value = {
            "name": "manufacturing-audit",
            "status": "fail",
            "error": "injected failure",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            result = workflow.execute(root, "validate", [design], False, False)
            cache = workflow.read_cache(root / ".work" / "pcb-workflow" / "cache.json")
            self.assertEqual(result["status"], "fail")
            self.assertNotIn(
                workflow.cache_key(workflow.Phase("manufacturing-audit"), [design]),
                cache,
            )

    @mock.patch.object(workflow.subprocess, "run")
    def test_phase_keeps_verbose_output_in_log_and_returns_small_failure(self, run: mock.Mock) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=["fake"], returncode=1, stdout="x" * 5000, stderr="failure\n",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            log = root / ".work" / "phase.log"
            outcome = workflow.run_phase(workflow.Phase("fake", ("fake",)), root, log)
            self.assertEqual(outcome["status"], "fail")
            self.assertLessEqual(len(outcome["error"]), workflow.MAX_ERROR_CHARS)
            self.assertGreater(len(log.read_text(encoding="utf-8")), 5000)

    @mock.patch.object(workflow.subprocess, "run")
    def test_failure_summary_redacts_repository_and_home_paths(self, run: mock.Mock) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=["fake"], returncode=1, stdout="", stderr=str(Path.home() / "secret") + "\n",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outcome = workflow.run_phase(
                workflow.Phase("fake", ("fake",)), root, root / ".work" / "phase.log"
            )
            self.assertNotIn(str(Path.home()), outcome["error"])
            self.assertIn("~/secret", outcome["error"])

    def test_cli_plan_emits_one_compact_json_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repo(root)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "plan", "--root", str(root)],
                capture_output=True,
                text=True,
                check=True,
            )
            lines = result.stdout.splitlines()
            self.assertEqual(len(lines), 1)
            payload = json.loads(lines[0])
            self.assertEqual(payload["status"], "planned")
            self.assertLess(len(result.stdout), 1000)

    def test_cli_can_plan_schematic_goal_without_running_it(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            (design / "schematic_topology.json").write_text("{}\n", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable, str(SCRIPT), "plan", "--for-goal",
                    "schematic-validate", "--root", str(root),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            payload = json.loads(result.stdout)
            self.assertEqual(payload["goal"], "schematic-validate")
            self.assertIn("schematic-validation-Example", payload["phases"])

    @mock.patch.object(workflow, "run_phase")
    def test_success_result_is_compact_while_details_stay_in_work_dir(self, run: mock.Mock) -> None:
        def successful_phase(phase: object, root: Path, log_path: Path) -> dict[str, object]:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            return {"name": phase.name, "status": "pass", "duration_ms": 5}

        run.side_effect = successful_phase
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            result = workflow.execute(root, "validate", [design], False, True)
            self.assertEqual(
                result["phases"],
                {"design-contract": "pass", "manufacturing-audit": "pass"},
            )
            self.assertNotIn("log_dir", result)
            summaries = list((root / ".work" / "pcb-workflow" / "runs").glob("*/summary.json"))
            self.assertEqual(len(summaries), 1)


    def test_pcb_review_uses_uncached_project_scoped_phases(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            phases = workflow.phase_plan(root, "pcb-review", False, [design])
            self.assertEqual([p.name for p in phases], ["design-contract", "pcb-review-Example"])
            self.assertFalse(phases[-1].cacheable)
            self.assertIn(str(design / "Example.kicad_pcb"), phases[-1].command)

    @mock.patch.object(workflow.subprocess, "run")
    def test_review_receipt_keeps_artifact_paths(self, run):
        run.return_value = mock.Mock(returncode=0, stdout=json.dumps({
            "status": "pass", "artifacts": {"png": "review.png"}
        }), stderr="")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = workflow.run_phase(workflow.Phase("pcb-review-Example", ("review",)), root, root / "log")
            self.assertEqual(result["evidence"]["artifacts"]["png"], "review.png")


    def test_manufacturing_cache_tracks_custom_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = self.make_repo(root)
            phase = workflow.Phase("manufacturing-audit", cacheable=True)
            first = workflow.fingerprint(root, [design], phase)
            (design / "Example.kicad_dru").write_text('(version 1)')
            self.assertNotEqual(first, workflow.fingerprint(root, [design], phase))


if __name__ == "__main__":
    unittest.main()
