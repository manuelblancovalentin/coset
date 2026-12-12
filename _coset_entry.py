"""Entry point of the ``coset`` command when coset is installed as a Python package.

The command is run from activated virtual and conda environments, and sometimes with
``PYTHONPATH`` pointing at a checkout. Python would then let those shadow coset's own code (a
checkout's ``coset`` package, an environment's ``tomli``). So before importing anything of coset,
this re-runs the same interpreter in isolated mode (``-I``: no ``PYTHON*`` variables, no current
directory on ``sys.path``). That keeps the guarantee the launcher ``bin/coset`` gives a checkout:
a project's Python never replaces coset's own runtime.

The one thing ``-I`` takes away that an installation can rely on is the user site-packages, where
``pip install --user`` puts coset. When this interpreter uses a user site, the isolated process
adds it back at its usual place, as Python itself would have.

``sys.argv[0]`` is restored to this launcher's path, because ``coset shell-init`` and
``coset init`` name the installed command in the shell code they print. Only coset's own
interpreter is isolated: ``os.environ`` is passed on unchanged. This module lives outside the
``coset`` package so that a different ``coset`` earlier on ``PYTHONPATH`` cannot replace it.
"""

import os
import sys

# argv[1] is the user site to restore ("" for none), argv[2] the launcher's path; the rest are
# coset's own arguments
_RUN = """import sys
us = sys.argv.pop(1)
sys.argv[0] = sys.argv.pop(1)
if us:
    import site
    n = len(sys.path)
    site.addsitedir(us)
    added = sys.path[n:]
    del sys.path[n:]
    i = next((k for k, p in enumerate(sys.path) if p.endswith(("site-packages", "dist-packages"))), len(sys.path))
    sys.path[i:i] = added
from coset.cli import main
sys.exit(main())
"""


def _user_site() -> str:
    """The user site-packages this interpreter would use, or "" if it uses none."""
    import site

    if not site.ENABLE_USER_SITE:
        return ""
    us = site.getusersitepackages()
    return us if os.path.isdir(us) else ""


def main() -> int:
    if not sys.flags.isolated and sys.executable:
        launcher = os.path.abspath(sys.argv[0])
        try:
            os.execv(
                sys.executable,
                [sys.executable, "-I", "-c", _RUN, _user_site(), launcher, *sys.argv[1:]],
            )
        except OSError:
            pass  # cannot re-execute: run as we are
    from coset.cli import main as cli_main

    return cli_main()
