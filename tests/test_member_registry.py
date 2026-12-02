import contextlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "Cowork Dashboard - Team Member Cowork Skill"
          / "cowork-dashboard-member" / "scripts" / "reconcile_taxonomy.py")
SPEC = importlib.util.spec_from_file_location("member_registry", SCRIPT)
registry = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(registry)


class MemberRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = pathlib.Path(self.temp.name)
        self.raw = self.work / "raw.json"
        self.raw.write_text(json.dumps({
            "meta": {"email": "runner@example.test", "generated": "2026-12-02"},
            "sessions": [{"id": "kept", "goal": "Prepare quarterly forecast"}],
        }))
        self.overrides = self.work / "working" / "overrides.json"
        self.memory = self.work / "private state" / "registry.json"

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--in", str(self.raw),
             "--overrides", str(self.overrides), *args],
            cwd=self.work, capture_output=True, text=True,
        )

    def test_run_only_never_resolves_or_loads_durable_memory(self):
        with mock.patch.object(registry, "registry_path_for") as resolve, \
                mock.patch.object(registry, "load_registry") as load, \
                contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            registry.main(str(self.raw), None, str(self.overrides), None, run_only=True)
        resolve.assert_not_called()
        load.assert_not_called()
        self.assertEqual(set(json.loads(self.overrides.read_text())), {"kept"})
        self.assertEqual({p.relative_to(self.work).as_posix()
                          for p in self.work.rglob("*") if p.is_file()},
                         {"raw.json", "working/overrides.json"})
        self.assertIn("RUN-ONLY", err.getvalue())
        self.assertIn("no durable registry saved", out.getvalue())
        result = self.run_cli("--run-only")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_explicit_private_registry_reuses_curated_names_from_another_cwd(self):
        first = self.run_cli("--registry", str(self.memory))
        self.assertEqual(first.returncode, 0, first.stderr)
        saved = json.loads(self.memory.read_text())
        self.assertEqual(saved["owner"], "runner@example.test")
        old = next(iter(saved["processes"]))
        saved["processes"]["Approved forecast process"] = saved["processes"].pop(old)
        for project in saved["projects"].values():
            project["process"] = "Approved forecast process"
        self.memory.write_text(json.dumps(saved))
        second = self.run_cli("--registry", str(self.memory))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(self.overrides.read_text())["kept"]["process"],
                         "Approved forecast process")

    def test_another_owner_is_not_used_for_alignment(self):
        self.memory.parent.mkdir()
        self.memory.write_text(json.dumps({
            "owner": "other@example.test",
            "processes": {"Private foreign process": {"keywords": ["forecast"]}},
            "projects": {},
        }))
        result = self.run_cli("--registry", str(self.memory))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Private foreign process", self.memory.read_text())
        self.assertNotIn("Private foreign process", self.overrides.read_text())

    def test_corrupt_registry_fails_without_reset_or_fallback(self):
        self.memory.parent.mkdir()
        self.memory.write_text("{invalid")
        result = self.run_cli("--registry", str(self.memory))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("JSONDecodeError", result.stderr)
        self.assertEqual(self.memory.read_text(), "{invalid")
        self.assertFalse(self.overrides.exists())

    def test_read_permission_failure_is_not_treated_as_empty_memory(self):
        with mock.patch("builtins.open", side_effect=PermissionError("read denied")):
            with self.assertRaisesRegex(PermissionError, "read denied"):
                registry.load_registry(str(self.memory), "runner@example.test")

    def test_registry_write_failure_requires_explicit_resolution(self):
        with mock.patch.object(registry.os, "makedirs",
                               side_effect=PermissionError("write denied")):
            with self.assertRaises(SystemExit) as failure:
                registry.main(str(self.raw), str(self.memory), str(self.overrides), None)
        message = str(failure.exception)
        self.assertIn(str(self.memory), message)
        self.assertIn("write denied", message)
        self.assertIn("No fallback was applied", message)
        self.assertIn("--run-only", message)
        self.assertFalse(self.memory.exists())
        self.assertFalse(self.overrides.exists())

    def test_run_only_and_registry_are_mutually_exclusive(self):
        result = self.run_cli("--registry", str(self.memory), "--run-only")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not allowed with argument", result.stderr)
        self.assertFalse(self.memory.exists())
        self.assertFalse(self.overrides.exists())


if __name__ == "__main__":
    unittest.main()
