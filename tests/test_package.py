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

from coset import DISTRIBUTION, __version__, cli, config, startup, upgrade
from coset.errors import CosetError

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

    def test_a_suffixed_installation_names_its_own_command(self):
        with tempfile.TemporaryDirectory() as d:
            for name, expected in (("coset-0.11.0a1", True), ("coset", True), ("cosetx", False), ("other", False)):
                exe = os.path.join(d, name)
                open(exe, "w").close()
                os.chmod(exe, 0o755)
                with mock.patch.object(cli, "TOOL_ROOT", Path(d) / "none"), \
                        mock.patch.object(cli.sys, "argv", [exe, "shell-init", "bash"]), \
                        mock.patch.object(cli.shutil, "which", return_value=None):
                    self.assertEqual(cli._package_command(), exe if expected else None, name)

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
        # Where coset is not installed (a checkout) the isolated process finds no `coset` at all;
        # where it is (an editable install) it runs the real command. Either way the decoy is not used.
        self.assertTrue(
            "No module named 'coset'" in result.stderr or result.stdout.startswith(". "),
            result.stdout + result.stderr,
        )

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


class NamingContractTests(unittest.TestCase):
    """One product (COSET), one command and import package (coset), one PyPI distribution
    (coset-cli): the three must never be conflated (docs/naming.md)."""

    def pyproject(self):
        return tomllib.loads((ROOT / "pyproject.toml").read_text())

    def test_the_distribution_is_coset_cli_everywhere_it_is_declared(self):
        self.assertEqual(DISTRIBUTION, "coset-cli")
        self.assertEqual(self.pyproject()["project"]["name"], DISTRIBUTION)
        release = (ROOT / "tools" / "release_check.py").read_text()
        self.assertEqual(re.search(r'^NAME = "([^"]+)"', release, re.M).group(1), DISTRIBUTION)
        self.assertIn('FILE_STEM = re.sub(r"[-_.]+", "_", NAME).lower()', release)

    def test_the_command_and_the_import_package_keep_their_names(self):
        project = self.pyproject()
        self.assertEqual(list(project["project"]["scripts"]), ["coset"])
        self.assertEqual(project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"], ["coset"])
        self.assertTrue((ROOT / "coset" / "__init__.py").is_file())
        self.assertFalse((ROOT / "coset_cli").exists())
        self.assertFalse((ROOT / "coset-cli").exists())

    def test_the_workflows_name_the_distribution_and_the_command_correctly(self):
        text = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        for index in ("https://pypi.org/project/", "https://test.pypi.org/project/"):
            self.assertIn(f"{index}{DISTRIBUTION}/", text)
            self.assertNotRegex(text, re.escape(index) + r"coset/")
        self.assertIn(f'"{DISTRIBUTION}==$V"', text)
        self.assertNotIn('"coset==$V"', text)
        self.assertIn('--title "COSET ', text)  # a release is titled by the product
        self.assertIn('coset --version)" = "coset $V"', text)  # the installed command is `coset`

    def test_the_version_does_not_depend_on_an_installed_distribution(self):
        # `coset --version` and the generated JSON read the constant in coset/__init__.py, so a
        # missing (or an unrelated) distribution named coset cannot change them.
        for path in [*(ROOT / "coset").glob("*.py"), ROOT / "_coset_entry.py"]:
            self.assertNotIn("importlib.metadata", path.read_text(), path.name)
            self.assertNotIn("pkg_resources", path.read_text(), path.name)

    def test_the_release_script_expects_normalized_file_names(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location("release_check", ROOT / "tools" / "release_check.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.NAME, "coset-cli")
        self.assertEqual(module.PACKAGE, "coset")
        self.assertEqual(module.COMMAND, "coset")
        self.assertEqual(module.FILE_STEM, "coset_cli")
        self.assertEqual(module.lock_name("0.11.0a1", "3.12"), "pylock.coset-cli-0-11-0a1-py312.toml")

    def test_upgrade_of_a_package_installation_points_at_the_package_manager(self):
        for prefix, first in (
            ("/home/u/.local/share/pipx/venvs/coset-cli", "pipx upgrade coset-cli"),
            ("/home/u/.local/share/uv/tools/coset-cli", "uv tool upgrade coset-cli"),
            ("/home/u/venv", "python -m pip install --upgrade coset-cli"),
        ):
            with mock.patch.object(upgrade, "PACKAGE_INSTALL", True), \
                    mock.patch.object(upgrade, "TOOL_ROOT", Path("/nonexistent/site-packages")), \
                    mock.patch.object(sys, "prefix", prefix):
                with self.assertRaises(CosetError) as caught:
                    upgrade._require_installation()
            self.assertIn(f"`{first}`", str(caught.exception))
            self.assertIn("coset-cli", str(caught.exception))


class NoVersionDriftTests(unittest.TestCase):
    def test_nothing_in_the_code_hardcodes_a_second_version(self):
        for path in (ROOT / "coset").glob("*.py"):
            text = path.read_text()
            if path.name == "__init__.py":
                continue
            self.assertIsNone(re.search(r'__version__\s*=\s*"', text), path.name)


if __name__ == "__main__":
    unittest.main()
