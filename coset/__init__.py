"""COSET (COmputational SETup): declarative working contexts for scientific computing.

The control plane of the tool that was called `proj` up to 0.10.1.
"""

__version__ = "0.11.0a1"

# The PyPI distribution that carries this tool: pyproject.toml's [project] name. The product is
# COSET, the import package is `coset` and the command is `coset`; only the commands of a package
# manager (pip, pipx, uv) use this name. Resolve package resources with the import package, never
# with the distribution.
DISTRIBUTION = "coset-cli"
