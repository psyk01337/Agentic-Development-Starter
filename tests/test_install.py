"""Tests for install.py. Run: python -m unittest tests.test_install"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import install

ALWAYS = {"ci", "core", "memory", "security"}
WEB = {"backend", "fastapi", "frontend", "frontend-e2e", "frontend-vitest-rtl", "nextjs", "react"}


def snapshot(folder):
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(folder).parts
    }


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = install.main(list(args))
    return code, out.getvalue() + err.getvalue()


class NewProjectTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()
        self.target = self.folder / "my-app"
        # The tools on this machine do not matter here, and asking them is slow.
        patcher = mock.patch.object(install, "run_doctor", return_value=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        git = mock.patch.object(install, "start_git")
        git.start()
        self.addCleanup(git.stop)

    def new(self, database="sqlite", target=None, *options):
        return run("new", "--profile", "web", "--database", database, "--into", str(target or self.target), *options)

    def test_project_has_only_the_rules_for_its_stack(self):
        for database, rule in (("sqlite", "sqlite"), ("postgres", "postgresql"), ("mariadb", "mariadb")):
            with self.subTest(database=database):
                target = self.folder / database
                code, output = self.new(database, target)
                self.assertEqual(code, 0, output)
                rules = {path.name.split(".")[0] for path in (target / ".github/instructions").iterdir()}
                self.assertEqual(rules, ALWAYS | WEB | {rule})
                skills = {path.name for path in (target / ".agents/skills").iterdir()}
                self.assertIn("web-quality", skills)
                self.assertFalse(skills & {"game-design", "embedded-bringup", "binary-analysis"})

    def test_project_ships_the_factory_contract(self):
        code, output = self.new()
        self.assertEqual(code, 0, output)
        shipped = self.target / ".github/factory.json"
        self.assertEqual(shipped.read_bytes(), (Path(install.ROOT) / ".github/factory.json").read_bytes())
        contract = json.loads(shipped.read_text(encoding="utf-8"))
        self.assertEqual((contract["environment"], contract["check"]), ("web", "python app/check.py"))
        self.assertIn("{spec}", contract["acceptance"])

    def test_rust_project_takes_only_the_rust_rules_and_no_factory_contract(self):
        target = self.folder / "rust-app"
        code, output = run("new", "--profile", "rust", "--into", str(target), "--sample")
        self.assertEqual(code, 0, output)
        rules = {path.name.split(".")[0] for path in (target / ".github/instructions").iterdir()}
        self.assertEqual(rules, ALWAYS | {"rust"})
        self.assertFalse((target / ".github/factory.json").exists(), "no factory environment exists for rust yet")
        self.assertIn("target/", (target / ".gitignore").read_text(encoding="utf-8"))
        self.assertTrue((target / "app/Cargo.toml").is_file())
        self.assertTrue((target / "app/Cargo.lock").is_file())
        self.assertTrue((target / "app/check.py").is_file())
        self.assertIn("cargo", (target / "app/check.py").read_text(encoding="utf-8"))
        policy = json.loads((target / ".github/roles/orchestration-policy.json").read_text(encoding="utf-8"))
        self.assertIn("cargo", policy["verificationCommands"])
        self.assertIn("**Stack:** Rust, Cargo", (target / "README.md").read_text(encoding="utf-8"))

    def test_running_twice_changes_nothing(self):
        self.new()
        before = snapshot(self.target)
        code, output = self.new()
        self.assertEqual(code, 0)
        self.assertIn("created 0 files", output)
        self.assertEqual(snapshot(self.target), before)

    def test_edited_files_are_kept_and_missing_files_return(self):
        self.new()
        (self.target / "README.md").write_text("mine\n", encoding="utf-8")
        (self.target / "AGENTS.md").unlink()
        code, output = self.new()
        self.assertEqual(code, 0)
        self.assertIn("README.md", output)
        self.assertEqual((self.target / "README.md").read_text(encoding="utf-8"), "mine\n")
        self.assertTrue((self.target / "AGENTS.md").is_file())

    def test_folder_with_other_files_is_refused_untouched(self):
        self.target.mkdir()
        (self.target / "work.txt").write_text("mine", encoding="utf-8")
        code, output = self.new()
        self.assertEqual(code, 2)
        self.assertIn("not empty", output)
        self.assertEqual(list(snapshot(self.target)), ["work.txt"])

    def test_switching_database_is_refused(self):
        self.new()
        before = snapshot(self.target)
        code, output = self.new("postgres")
        self.assertEqual(code, 2)
        self.assertIn("web/sqlite", output)
        self.assertEqual(snapshot(self.target), before)

    def test_sample_app_is_copied_without_build_output(self):
        source = self.folder / "sample"
        for path in ("README.md", "web/page.ts", "web/node_modules/x/index.js", "web/.next/a.js", "api/notes.db"):
            (source / path).parent.mkdir(parents=True, exist_ok=True)
            (source / path).write_text(f"sample {path}\n", encoding="utf-8")
        load_plan = install.load_plan

        def plan_with_fake_sample(*args):
            return {**load_plan(*args), "sample": str(source)}

        with mock.patch.object(install, "load_plan", plan_with_fake_sample):
            code, output = self.new("sqlite", None, "--sample")
        self.assertEqual(code, 0, output)
        self.assertEqual(set(snapshot(self.target / "app")), {"README.md", "web/page.ts"})
        self.assertIn("sample README.md", (self.target / "app/README.md").read_text(encoding="utf-8"))
        self.assertIn("app/check.py", (self.target / "README.md").read_text(encoding="utf-8"))

    def test_sample_is_refused_where_it_does_not_fit(self):
        code, output = self.new("postgres", None, "--sample")
        self.assertEqual(code, 2)
        self.assertIn("sqlite", output)
        self.assertFalse(self.target.exists())
        self.new()
        before = snapshot(self.target)
        code, output = self.new("sqlite", None, "--sample")
        self.assertEqual(code, 2)
        self.assertIn("without the sample app", output)
        self.assertEqual(snapshot(self.target), before)

    def test_target_inside_the_starter_is_refused(self):
        target = install.ROOT / "app" / "new-app"
        code, _ = self.new(target=target)
        self.assertEqual(code, 2)
        self.assertFalse(target.exists())

    def test_linked_folder_cannot_redirect_writes(self):
        self.new()
        outside = self.folder / "outside"
        outside.mkdir()
        (self.target / "docs").rename(self.folder / "old-docs")
        try:
            (self.target / "docs").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("this account may not create symbolic links")
        code, output = self.new()
        self.assertEqual(code, 2, output)
        self.assertEqual(list(outside.iterdir()), [])


class GitTest(unittest.TestCase):
    def start(self, folder):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            install.start_git(folder)
        return out.getvalue()

    def test_project_gets_its_own_repository_or_a_warning(self):
        with tempfile.TemporaryDirectory() as temporary:
            outer = Path(temporary).resolve()
            nested = outer / "nested"
            nested.mkdir()
            self.assertIn("Started", self.start(outer))
            self.assertTrue((outer / ".git").is_dir())
            self.assertEqual(self.start(outer), "")
            self.assertIn("inside another Git repository", self.start(nested))
            self.assertFalse((nested / ".git").exists())


class DoctorTest(unittest.TestCase):
    def check(self, script, **extra):
        tool = {"name": "probe", "command": [sys.executable, "-c", script], **extra}
        return install.check_tool(tool)

    def test_version_is_compared_as_numbers(self):
        self.assertEqual(self.check("print('v10.2.0')", minimum="9.9"), (True, "10.2.0"))
        ok, detail = self.check("print('v9.9.0')", minimum="10.0")
        self.assertFalse(ok)
        self.assertIn("too old", detail)

    def test_silent_success_is_not_ready(self):
        self.assertFalse(self.check("pass")[0])

    def test_failure_is_not_ready_even_with_a_version(self):
        self.assertFalse(self.check("print('1.2.3'); raise SystemExit(1)")[0])

    def test_missing_required_tool_fails_and_optional_does_not(self):
        missing = {"name": "gone", "command": ["no-such-tool-here"], "install": "somewhere"}
        plan = {"profile": "x", "database": None, "tools": [missing]}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(install.run_doctor(plan))
            plan["tools"] = [{**missing, "required": False}]
            self.assertTrue(install.run_doctor(plan))


class LinkTest(unittest.TestCase):
    def test_dead_entries_and_their_empty_section_are_removed(self):
        text = "# T\n\n## Gone\n\n- [a](a.md)\n\n## Kept\n\n- [b](b.md)\n- [w](https://x.test/a.md)\n"
        cleaned = install.drop_dead_links("docs/i.md", text, {"docs/b.md"})
        self.assertEqual(cleaned, "# T\n\n## Kept\n\n- [b](b.md)\n- [w](https://x.test/a.md)\n")

    def test_dead_link_in_a_sentence_is_an_error(self):
        with self.assertRaises(install.InstallError):
            install.drop_dead_links("i.md", "Read [a](a.md) first.\n", set())


if __name__ == "__main__":
    unittest.main()
