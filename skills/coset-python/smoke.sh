#!/usr/bin/env bash
# Smoke test of skills/coset-python/SKILL.md: runs its commands with the real coset in a scratch HOME and a scratch shared registry,
# linking absolute prefixes (folders with a conda-meta folder, nothing is built or run). Name lookups use micromamba when it is installed.
# Writes only inside the scratch folder, needs no sudo. The activation failure check also needs Lmod and is skipped without it.
#   COSET_BIN=/path/to/bin/coset bash skills/coset-python/smoke.sh      (default: `coset` on PATH, else this checkout)
set -u
S=$(mktemp -d)
trap 'chmod -R u+rwx "$S" 2>/dev/null; rm -rf "$S"' EXIT
fail=0
ok()   { printf 'ok   %s\n' "$1"; }
bad()  { printf 'FAIL %s\n' "$1"; fail=1; }
skip() { printf 'skip %s\n' "$1"; }

COSET_BIN=${COSET_BIN:-$(command -v coset 2>/dev/null || true)}
[ -x "${COSET_BIN:-}" ] || COSET_BIN=$(cd "$(dirname "$0")/../.." 2>/dev/null && pwd)/bin/coset
[ -x "$COSET_BIN" ] || { skip "coset is not installed on this machine"; exit 0; }
ROOT=$(cd "$(dirname "$(readlink -f "$COSET_BIN")")/.." && pwd)
U=$(id -un); G=$(id -gn)
MAMBA_DIR=$(dirname "$(command -v micromamba 2>/dev/null || echo /nonexistent/x)")
mkdir -p "$S/work/demo" "$S/work/mine" "$S/envs/base/conda-meta" "$S/envs/mine/conda-meta" "$S/shared"

coset() {  # PATH has micromamba only when it is installed
  env -i HOME="$S" USER="$U" PATH="/usr/bin:/bin:$MAMBA_DIR" LC_ALL=C.UTF-8 TERM=dumb COSET_COLOR=never \
    COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" MAMBA_ROOT_PREFIX="$S/mamba" \
    COSET_SHARED_REGISTRY="$S/shared" COSET_GROUP="$G" "$COSET_BIN" "$@" 2>&1
}
has() { grep -qF -- "$2" <<<"$1"; }

coset --version | grep -q '^coset ' || { bad "coset --version"; exit 1; }
coset create demo --shared --root "$S/work/demo" >/dev/null

out=$(coset set-python-env --env demo "$S/envs/base")
has "$out" "Linked micromamba environment" && ok "set-python-env links a prefix" || bad "set-python-env: $out"
out=$(coset info --env demo)
has "$out" "$S/envs/base" && has "$out" "Python manager       micromamba" && ok "coset info shows the manager and the environment" || bad "info: $out"
out=$(coset set-python-env --env demo "$S/envs/nosuch"); has "$out" "not a micromamba environment prefix" && ok "a prefix that is not an environment is refused" || bad "bad prefix: $out"

if command -v micromamba >/dev/null 2>&1; then
  has "$(coset python-env list)" "base" && ok "coset python-env list lists the manager's environments" || bad "python-env list"
  out=$(coset set-python-env --env demo nosuchenv-zz; echo rc=$?)
  has "$out" "unknown micromamba environment 'nosuchenv-zz'; run \`coset python-env list --manager micromamba\`" && has "$out" "rc=2" && ok "an unknown environment name is an error that says what to run" || bad "unknown name: $out"
else
  skip "micromamba is not installed: name lookups not checked"
fi
out=$(env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" COSET_SHARED_REGISTRY="$S/shared" COSET_GROUP="$G" "$COSET_BIN" set-python-env --env demo somename 2>&1)
has "$out" "micromamba is not available" && ok "a manager that is not on PATH says so" || bad "no manager: $out"

# Your own environment with a shared project.
RECORD_BEFORE=$(cat "$S/shared/demo/project.toml")
out=$(coset set-python-env --env demo --mine "$S/envs/mine" --manager conda)
has "$out" "The shared environment is unchanged for everyone else" && ok "--mine says the shared environment is unchanged" || bad "--mine: $out"
FILE="$S/.config/coset/projects/demo.toml"
[ -f "$FILE" ] && [ "$(stat -c %a "$FILE")" = 600 ] && grep -q '^manager = "conda"' "$FILE" && grep -q "^environment = \"$S/envs/mine\"" "$FILE" && ok "your link is in ~/.config/coset/projects/demo.toml, mode 600" || bad "personal file: $(cat "$FILE" 2>&1)"
[ "$(cat "$S/shared/demo/project.toml")" = "$RECORD_BEFORE" ] && ok "the shared record is unchanged" || bad "the shared record changed"
out=$(coset info --env demo); has "$out" "Python override" && has "$out" "yours; the shared environment links $S/envs/base" && ok "info shows the override and the shared link" || bad "info override: $out"
out=$(coset status --env demo --json); has "$out" '"environment_source": "override"' && ok "status --json has environment_source: override" || bad "status json: $out"
out=$(coset env show demo); has "$out" "$S/envs/mine" && ok "the generated environment uses yours" || bad "env show: $out"
out=$(env -i HOME="$S/other" USER=other PATH=/usr/bin:/bin COSET_HOME="$S/other/.coset" COSET_CACHE_HOME="$S/other/cache" COSET_SITE_CONFIG="$S/no-site.toml" COSET_SHARED_REGISTRY="$S/shared" COSET_GROUP="$G" "$COSET_BIN" status --env demo --json 2>&1)
has "$out" '"environment_source": "shared"' && ok "another person's view is the shared one" || bad "other view: $out"
out=$(coset set-python-env --env demo --mine --unset)
has "$out" "It uses the shared environment's again" && [ ! -e "$FILE" ] && ok "--mine --unset removes your file" || bad "unset: $out"
out=$(coset set-python-env --env demo --mine --unset); has "$out" "you have no Python override for 'demo'" && ok "unset with nothing set is an error" || bad "unset twice: $out"
# The 0.9.0 location still counts.
mkdir -p "$S/.coset/overrides"
printf 'schema = 1\n\n[python]\nmanager = "micromamba"\nenvironment = "%s"\n' "$S/envs/mine" > "$S/.coset/overrides/demo.toml"
has "$(coset status --env demo --json)" '"environment_source": "override"' && ok "an older ~/.coset/overrides file is still read" || bad "legacy file ignored"
coset set-python-env --env demo --mine --unset >/dev/null
[ ! -e "$S/.coset/overrides/demo.toml" ] && ok "--unset removes the older file too" || bad "legacy file left"
mkdir -p "$S/.config/coset/projects"; printf 'schema = 1\n[python]\nmanager = "pip"\nenvironment = "x"\n' > "$FILE"; chmod 600 "$FILE"
out=$(coset status --env demo); has "$out" "python.manager must be one of" && ok "an invalid file of yours is reported, naming the problem" || bad "invalid file: $out"
rm -f "$FILE"
coset create own --root "$S/work/mine" >/dev/null
out=$(coset set-python-env --env own --mine "$S/envs/mine"); has "$out" "is your own environment: link its Python environment" && ok "--mine is refused for your own environment" || bad "--mine on own: $out"

# Dependency file and stamp.
printf 'name: base\n' > "$S/work/demo/environment.yml"
coset config --env demo python.spec='${project.root}/environment.yml' >/dev/null
has "$(coset status --env demo)" "never stamped" && ok "an unstamped dependency file says so" || bad "never stamped"
has "$(coset python-env stamp --env demo)" "Stamped demo: environment.yml" && has "$(coset status --env demo)" "unchanged since" && ok "stamp records the file; status says unchanged" || bad "stamp"
printf 'dependencies: [numpy]\n' >> "$S/work/demo/environment.yml"
out=$(coset status --env demo; echo rc=$?)
has "$out" "the environment is behind it" && has "$out" "rc=2" && ok "a changed file is drift, exit 2" || bad "behind: $out"
has "$(coset status --env demo --json)" '"state": "behind"' && ok "status --json has python.dependencies.state" || bad "json state"

# Activation needs the manager's shell hook; without it the activation fails and rolls back.
LMOD_INIT=${LMOD_INIT:-/usr/share/lmod/lmod/init/bash}; LMOD_CMD_PATH=${LMOD_CMD_PATH:-/usr/share/lmod/lmod/libexec/lmod}
if [ -r "$LMOD_INIT" ] && [ -x "$LMOD_CMD_PATH" ] && [ -r "$ROOT/shell/init.bash" ]; then
  out=$(env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TERM=dumb COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" \
    COSET_SITE_CONFIG="$S/no-site.toml" COSET_SHARED_REGISTRY="$S/shared" COSET_GROUP="$G" bash --noprofile --norc -c "
    export LMOD_CMD=$LMOD_CMD_PATH LMOD_ALLOW_ROOT_USE=yes; . $LMOD_INIT; . $ROOT/shell/init.bash
    coset activate demo; echo rc=\$?; echo active=\${COSET_ACTIVE:-none}" 2>&1)
  has "$out" "shell integration is unavailable; initialize it in your startup file" && has "$out" "active=none" && ok "no manager hook: activation fails, says why, and leaves nothing active" || bad "activation without hook: $out"
else
  skip "Lmod is not installed: the activation failure was not checked"
fi

[ "$fail" = 0 ] && echo "ALL OK" || { echo "FAILURES"; exit 1; }
