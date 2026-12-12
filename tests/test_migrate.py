from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from coset import legacy, migrate, startup
from coset.cli import main
from coset.config import load_config
from coset.doctor import run_checks
from coset.errors import CosetError

DOCUMENT = """schema = 1

[project]
name = "{name}"
root = "{root}"

[hooks]
startup = [{{ argv = ["{hook}"] }}]
shutdown = []

[aliases]
here = "ls"
"""


def tree(path: Path) -> dict[str, tuple[str, int]]:
    """Every file under `path` with its digest and mode, to compare before and after."""
    found = {}
    for item in sorted(path.rglob("*")) if path.exists() else []:
        if item.is_file() and not item.is_symlink():
            found[str(item.relative_to(path))] = (
                hashlib.sha256(item.read_bytes()).hexdigest(),
                stat.S_IMODE(item.stat().st_mode),
            )
    return found


class MigrateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.home = self.base / "home"
        self.home.mkdir()
        self.work = self.base / "work"
        self.work.mkdir()
        keep = {"PATH", "LANG", "LC_ALL", "TMPDIR"}
        clean = {k: v for k, v in os.environ.items() if k in keep}
        clean["HOME"] = str(self.home)
        self.patch = patch.dict(os.environ, clean, clear=True)
        self.patch.start()
        self.old_home = self.home / ".proj"
        self.old_config = self.home / ".config" / "proj"
        self.new_home = self.home / ".coset"
        self.new_config = self.home / ".config" / "coset"

    def tearDown(self):
        self.patch.stop()
        self.temp.cleanup()

    # --- fixtures -----------------------------------------------------------------

    def old_environment(self, name: str, hook: str = "true", extra: str = "") -> Path:
        directory = self.old_home / "envs" / name
        directory.mkdir(parents=True, exist_ok=True)
        document = directory / "project.toml"
        document.write_text(DOCUMENT.format(name=name, root=self.work, hook=hook) + extra)
        (directory / "notes.txt").write_text(f"notes of {name}\n")
        return document

    def old_settings(self, name: str = "demo") -> Path:
        folder = self.old_config / "projects"
        folder.mkdir(parents=True, exist_ok=True)
        os.chmod(folder, 0o700)
        path = folder / f"{name}.toml"
        path.write_text('schema = 1\n[behavior]\nactivate_directory = "${project.root}/${user}"\n')
        os.chmod(path, 0o600)
        return path

    def old_config_file(self, text: str = 'python_manager = "conda"\n') -> Path:
        self.old_config.mkdir(parents=True, exist_ok=True)
        path = self.old_config / "config.toml"
        path.write_text(text)
        return path

    def run_migrate(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["migrate", *args])
        return code, out.getvalue(), err.getvalue()

    def snapshot_old(self):
        return tree(self.old_home), tree(self.old_config)

    # --- dry run and apply --------------------------------------------------------

    def test_a_dry_run_says_what_it_would_do_and_changes_nothing(self):
        self.old_environment("demo")
        self.old_settings()
        self.old_config_file()
        before = self.snapshot_old()
        code, out, _ = self.run_migrate()
        self.assertEqual(code, 0)
        self.assertIn("dry run", out)
        self.assertIn(str(self.new_home / "envs" / "demo" / "project.toml"), out)
        self.assertFalse(self.new_home.exists())
        self.assertFalse(self.new_config.exists())
        self.assertEqual(self.snapshot_old(), before)

    def test_apply_copies_documents_settings_and_configuration_with_their_modes(self):
        self.old_environment("demo")
        self.old_environment("other")
        self.old_settings("demo")
        self.old_config_file()
        before = self.snapshot_old()
        code, out, _ = self.run_migrate("--apply")
        self.assertEqual(code, 0, out)
        self.assertEqual(tree(self.new_home / "envs"), tree(self.old_home / "envs"))
        self.assertEqual(
            tree(self.new_config / "projects"), tree(self.old_config / "projects")
        )
        self.assertEqual(
            (self.new_config / "config.toml").read_text(), 'python_manager = "conda"\n'
        )
        # the person's own file stays private, and so does its folder
        self.assertEqual(stat.S_IMODE((self.new_config / "projects" / "demo.toml").stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE((self.new_config / "projects").stat().st_mode), 0o700)
        # the old data is a copy source, never changed (a shell opened before the rename reads it)
        self.assertEqual(self.snapshot_old(), before)
        # and coset now lists what was migrated
        with patch.dict(os.environ):
            names = sorted(p.name for p in (load_config().registry).iterdir())
        self.assertEqual(names, ["demo", "other"])

    def test_the_second_run_finds_everything_in_place_and_records_nothing(self):
        self.old_environment("demo")
        self.run_migrate("--apply")
        records = sorted((self.new_home / "migrations").iterdir())
        code, out, _ = self.run_migrate("--apply")
        self.assertEqual(code, 0)
        self.assertIn("nothing to migrate", out)
        self.assertEqual(sorted((self.new_home / "migrations").iterdir()), records)

    def test_nothing_to_migrate_on_a_fresh_installation(self):
        code, out, _ = self.run_migrate("--apply")
        self.assertEqual(code, 0)
        self.assertIn("nothing to migrate", out)
        self.assertFalse((self.new_home / "migrations").exists())

    def test_overrides_of_the_0_9_0_layout_are_copied_as_they_are(self):
        folder = self.old_home / "overrides"
        folder.mkdir(parents=True)
        (folder / "demo.toml").write_text('schema = 1\n[python]\nenvironment = "x"\n')
        self.run_migrate("--apply")
        self.assertEqual(tree(self.new_home / "overrides"), tree(folder))

    def test_a_registry_the_old_configuration_moved_is_not_copied(self):
        elsewhere = self.base / "elsewhere"
        elsewhere.mkdir()
        self.old_config_file(f'registry = "{elsewhere}"\n')
        self.old_environment("demo")  # under the old home's default registry: no longer the registry
        code, out, _ = self.run_migrate("--apply")
        self.assertIn("moves the registry elsewhere", out)
        self.assertFalse((self.new_home / "envs").exists())
        self.assertIn(str(elsewhere), (self.new_config / "config.toml").read_text())

    # --- conflicts ----------------------------------------------------------------

    def conflicting(self):
        old = self.old_environment("demo")
        mine = self.new_home / "envs" / "demo" / "project.toml"
        mine.parent.mkdir(parents=True)
        mine.write_text(old.read_text() + "# edited with coset\n")
        return old, mine

    def test_conflicts_stop_the_migration_before_anything_is_written(self):
        old, mine = self.conflicting()
        self.old_environment("another")
        before = tree(self.new_home)
        with self.assertRaises(CosetError) as caught:
            migrate.apply(load_config(), migrate.collect(load_config(), []), "abort")
        self.assertIn(str(mine), str(caught.exception))
        self.assertEqual(tree(self.new_home), before)
        self.assertFalse((self.new_home / "envs" / "another").exists())

    def test_skip_keeps_the_coset_file_and_copies_the_rest(self):
        old, mine = self.conflicting()
        self.old_environment("another")
        kept = mine.read_text()
        code, _, _ = self.run_migrate("--apply", "--conflicts", "skip")
        self.assertEqual(code, 0)
        self.assertEqual(mine.read_text(), kept)
        self.assertTrue((self.new_home / "envs" / "another" / "project.toml").is_file())

    def test_replace_uses_the_old_file_and_backs_the_new_one_up(self):
        old, mine = self.conflicting()
        edited = mine.read_text()
        self.run_migrate("--apply", "--conflicts", "replace")
        self.assertEqual(mine.read_text(), old.read_text())
        backups = list((self.new_home / "migrations").glob("*/backup/*project.toml"))
        self.assertEqual([b.read_text() for b in backups], [edited])

    # --- rollback -----------------------------------------------------------------

    def test_rollback_removes_what_was_created_and_restores_what_was_replaced(self):
        old, mine = self.conflicting()
        edited = mine.read_text()
        self.old_environment("another")
        self.old_settings()
        self.run_migrate("--apply", "--conflicts", "replace")
        code, out, _ = self.run_migrate("--rollback")
        self.assertEqual(code, 0)
        self.assertEqual(mine.read_text(), edited)
        self.assertFalse((self.new_home / "envs" / "another").exists())
        self.assertFalse((self.new_config / "projects").exists())
        # a second rollback has nothing left to undo
        _, again, _ = self.run_migrate("--rollback")
        self.assertIn("nothing to roll back", again)
        self.assertIn("rolled-back", "\n".join(migrate.history(load_config())))

    def test_rollback_keeps_a_file_that_changed_since_unless_forced(self):
        self.old_environment("demo")
        self.run_migrate("--apply")
        document = self.new_home / "envs" / "demo" / "project.toml"
        document.write_text(document.read_text() + "# mine\n")
        _, out, _ = self.run_migrate("--rollback")
        self.assertTrue(document.is_file())
        self.assertIn("changed since the migration", out)
        # migrating again after a rollback works, and a forced rollback removes it
        self.run_migrate("--rollback", "--force")
        self.assertFalse(document.exists())

    def test_rollback_of_an_unknown_migration_is_an_error(self):
        with self.assertRaises(CosetError):
            migrate.rollback(load_config(), "nope", False)

    # --- startup files ------------------------------------------------------------

    LEGACY_RC = (
        "export KEEP=1\n"
        "\n"
        "# >>> proj initialize >>>\n"
        "# Managed by `proj init`; edits inside this block are replaced.\n"
        "if [ -r /opt/proj/shell/init.bash ]; then\n"
        "    . /opt/proj/shell/init.bash\n"
        "fi\n"
        "# <<< proj initialize <<<\n"
        "\n"
        "alias ll='ls -l'\n"
    )

    def test_the_old_block_is_replaced_and_nothing_else_in_the_file_changes(self):
        rc = self.home / ".bashrc"
        rc.write_text(self.LEGACY_RC)
        os.chmod(rc, 0o640)
        code, out, _ = self.run_migrate("--apply")
        text = rc.read_text()
        self.assertEqual(code, 0)
        self.assertNotIn("proj initialize", text)
        self.assertEqual(text.count(startup.BEGIN), 1)
        self.assertIn("export KEEP=1\n", text)
        self.assertIn("alias ll='ls -l'\n", text)
        self.assertIn("init.bash", text)
        self.assertEqual(stat.S_IMODE(rc.stat().st_mode), 0o640)
        self.assertIn("/opt/proj", out)  # it says where the old tool was loaded from
        # idempotent: the second run changes nothing
        again = rc.read_text()
        self.run_migrate("--apply")
        self.assertEqual(rc.read_text(), again)

    def test_rollback_puts_the_old_startup_file_back_byte_for_byte(self):
        rc = self.home / ".bashrc"
        rc.write_text(self.LEGACY_RC)
        self.run_migrate("--apply")
        self.run_migrate("--rollback")
        self.assertEqual(rc.read_text(), self.LEGACY_RC)

    def test_a_startup_file_without_the_old_block_is_not_touched(self):
        rc = self.home / ".bashrc"
        original = "export A=1\n"
        rc.write_text(original)
        self.run_migrate("--apply")
        self.assertEqual(rc.read_text(), original)

    def test_no_startup_leaves_startup_files_alone(self):
        rc = self.home / ".bashrc"
        rc.write_text(self.LEGACY_RC)
        self.run_migrate("--apply", "--no-startup")
        self.assertEqual(rc.read_text(), self.LEGACY_RC)

    def test_init_replaces_the_old_block_too(self):
        rc = self.home / ".bashrc"
        rc.write_text(self.LEGACY_RC)
        out = io.StringIO()
        with redirect_stdout(out):
            main(["init", "--shell", "bash", "--rc", str(rc)])
        self.assertNotIn("proj initialize", rc.read_text())
        self.assertEqual(rc.read_text().count(startup.BEGIN), 1)
        self.assertIn("replaced the block of the former name", out.getvalue())
        with redirect_stdout(io.StringIO()):
            main(["init", "--shell", "bash", "--rc", str(rc), "--reverse"])
        text = rc.read_text()
        self.assertNotIn("initialize", text)
        self.assertIn("export KEEP=1\n", text)
        self.assertIn("alias ll='ls -l'\n", text)

    # --- what is only reported ----------------------------------------------------

    def test_references_to_the_old_tool_are_reported_and_copied_unchanged(self):
        document = self.old_environment(
            "demo", hook="/opt/proj/bin/prepare", extra='[environment]\nNOTE = "see PROJ_HOME"\n'
        )
        _, out, _ = self.run_migrate("--apply")
        self.assertIn("mention the former tool", out)
        self.assertIn("/opt/proj/bin/prepare", out)
        self.assertIn("PROJ_HOME", out)
        # the word "project" is not a reference
        self.assertNotIn("name = \"demo\"", out)
        self.assertEqual((self.new_home / "envs" / "demo" / "project.toml").read_text(), document.read_text())

    def test_old_variables_still_set_are_named_with_their_new_spelling(self):
        with patch.dict(os.environ, {"PROJ_HOME": str(self.old_home), "PROJ_ACTIVE": "demo"}):
            self.old_environment("demo")
            _, out, _ = self.run_migrate()
        self.assertIn("PROJ_HOME  ->  COSET_HOME", out)
        self.assertIn("holds the environment 'demo'", out)
        # a former-name variable is never read as a setting
        with patch.dict(os.environ, {"PROJ_HOME": str(self.base / "elsewhere")}):
            self.assertEqual(load_config().coset_home, self.new_home)

    def test_the_old_cache_is_left_alone(self):
        cache = self.home / ".cache" / "proj" / "modulefiles" / "project"
        cache.mkdir(parents=True)
        (cache / "demo.lua").write_text("-- old\n")
        self.old_environment("demo")
        _, out, _ = self.run_migrate("--apply")
        self.assertIn("is left as it is", out)
        self.assertEqual((cache / "demo.lua").read_text(), "-- old\n")
        self.assertFalse((self.home / ".cache" / "coset").exists() and (self.home / ".cache" / "coset" / "modulefiles" / "project" / "demo.lua").exists())

    def test_doctor_names_a_migration_that_is_still_to_do_and_then_not(self):
        self.old_environment("demo")
        def former():
            return next(c.detail for c in run_checks(load_config()) if c.name == "former name")
        self.assertIn("run `coset migrate`", former())
        self.run_migrate("--apply")
        self.assertIn("already copied", former())

    def test_the_same_directory_is_refused(self):
        with patch.dict(os.environ, {"COSET_HOME": str(self.old_home)}):
            with self.assertRaises(CosetError):
                migrate.collect(load_config())

    def test_a_manifest_records_every_change_privately(self):
        self.old_environment("demo")
        self.run_migrate("--apply")
        [record] = list((self.new_home / "migrations").iterdir())
        manifest = json.loads((record / "manifest.json").read_text())
        self.assertEqual(manifest["status"], "applied")
        self.assertTrue(any(item["path"].endswith("project.toml") for item in manifest["created"]))
        self.assertEqual(stat.S_IMODE(record.stat().st_mode), 0o700)

    def test_legacy_reference_pattern(self):
        pattern = legacy.REFERENCE
        for text in ("/opt/proj/bin/x", "proj activate x", "~/.proj/envs", "PROJ_HOME", "run proj"):
            self.assertTrue(pattern.search(text), text)
        for text in ("project", "projects/atlas", "the project root", "reproj"):
            self.assertFalse(pattern.search(text), text)


if __name__ == "__main__":
    unittest.main()
