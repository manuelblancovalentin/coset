"""What makes coset installable as a Python package (pipx, uv tool, pip)."""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

from coset import __version__, cli, config, startup

ROOT = Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    def test_the_version_has_one_source(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())
        self.assertIn("version", project["project"]["dynamic"])
        self.assertNotIn("version", project["project"])
        self.assertEqual(project["tool"]["hatch"]["version"]["path"], "coset/__init__.py")
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+((a|b|rc)\d+)?$")

    def test_everything_the_wheel_ships_exists(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())
        wheel = project["tool"]["hatch"]["build"]["targets"]["wheel"]
        for source in [*wheel["force-include"], *wheel["shared-data"]]:
            self.assertTrue((ROOT / source).exists(), source)
        entry = project["project"]["scripts"]["coset"]
        self.assertEqual(entry, "_coset_entry:main")
        self.assertTrue((ROOT / "_coset_entry.py").is_file())

    def test_a_checkout_finds_its_own_adapter_and_site_config(self):
        self.assertEqual(config.DATA_ROOT, config.TOOL_ROOT)
        self.assertEqual(config.SITE_CONFIG, config.TOOL_ROOT / "etc" / "config.toml")
        self.assertIsNone(cli._package_command())

    def test_shell_init_prints_the_adapter_of_a_checkout(self):
        out = io.StringIO()
        args = cli.build_parser().parse_args(["shell-init", "bash"])
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.cmd_shell_init(None, args), 0)
        self.assertEqual(out.getvalue().splitlines(), [f". {config.DATA_ROOT}/shell/init.bash"])
        self.assertNotIn("COSET_EXECUTABLE", out.getvalue())

    def test_shell_init_names_the_installed_command_of_a_package(self):
        out = io.StringIO()
        args = cli.build_parser().parse_args(["shell-init", "zsh"])
        with mock.patch.object(cli, "_package_command", return_value="/venv/bin/coset"), \
                contextlib.redirect_stdout(out):
            cli.cmd_shell_init(None, args)
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[0], "export COSET_EXECUTABLE=/venv/bin/coset")
        self.assertTrue(lines[1].startswith(". ") and lines[1].endswith("/shell/init.zsh"))

    def test_the_startup_block_exports_the_command_only_for_a_package(self):
        plain = startup.block("/x/init.bash")
        self.assertNotIn("COSET_EXECUTABLE", plain)
        packaged = startup.block("/x/init.bash", "/venv/bin/coset")
        self.assertIn("    export COSET_EXECUTABLE=/venv/bin/coset\n    . /x/init.bash\n", packaged)
        rewritten = startup.rewrite("alias a=b\n", "/x/init.bash", False, "/venv/bin/coset")
        self.assertTrue(rewritten.startswith("alias a=b\n"))
        self.assertEqual(startup.rewrite(rewritten, "/x/init.bash", True), "alias a=b\n")

    def test_the_launcher_isolates_the_interpreter_from_pythonpath(self):
        # A decoy `coset` first on PYTHONPATH must never be imported: the launcher
        # re-runs Python with -I. (Here coset itself is not installed, so the isolated
        # process finds no `coset` at all, which is exactly what shows PYTHONPATH was ignored.)
        with tempfile.TemporaryDirectory() as decoy:
            package = Path(decoy) / "coset"
            package.mkdir()
            (package / "__init__.py").write_text("")
            (package / "cli.py").write_text("def main():\n    print('decoy main')\n    return 0\n")
            code = (
                "import sys; sys.argv = ['/some/bin/coset', 'shell-init', 'bash']; "
                "import _coset_entry; raise SystemExit(_coset_entry.main())"
            )
            env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
            env["PYTHONPATH"] = f"{decoy}{os.pathsep}{ROOT}"
            result = subprocess.run(
                [sys.executable, "-c", code], cwd=tempfile.gettempdir(), env=env, capture_output=True, text=True
            )
        self.assertNotIn("decoy main", result.stdout)
        self.assertIn("No module named 'coset'", result.stderr)

    def test_the_launcher_hands_the_command_path_and_arguments_on(self):
        import _coset_entry

        # the code the isolated interpreter runs, with the final call replaced by a print
        probe = _coset_entry._RUN.replace("from coset.cli import main\nsys.exit(main())", "print(sys.argv)")
        out = subprocess.run(
            [sys.executable, "-I", "-c", probe, "", "/some/bin/coset", "shell-init", "bash"],
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertEqual(out.strip(), "['/some/bin/coset', 'shell-init', 'bash']")
        # and the real thing, with coset importable, runs the CLI
        real = _coset_entry._RUN
        out = subprocess.run(
            [sys.executable, "-I", "-c", real, str(ROOT), "/some/bin/coset", "shell-init", "bash"],
            capture_output=True, text=True,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(out.stdout.startswith(". "))


class NoVersionDriftTests(unittest.TestCase):
    def test_nothing_in_the_code_hardcodes_a_second_version(self):
        for path in (ROOT / "coset").glob("*.py"):
            text = path.read_text()
            if path.name == "__init__.py":
                continue
            self.assertIsNone(re.search(r'__version__\s*=\s*"', text), path.name)


if __name__ == "__main__":
    unittest.main()
