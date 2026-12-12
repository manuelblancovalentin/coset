#!/usr/bin/env bash
# Smoke test of skills/coset-modules/SKILL.md: runs its commands with the real coset and real Lmod against INVENTED modules in a scratch
# module folder (gcc, cmake, simtool, pdk-demo, suite-team, toola, toolb), a scratch HOME and registries. Writes only inside the scratch folder.
#   COSET_BIN=/path/to/bin/coset bash skills/coset-modules/smoke.sh      (default: `coset` on PATH, else this checkout)
set -u
S=$(mktemp -d)
trap 'rm -rf "$S"' EXIT
fail=0
ok()   { printf 'ok   %s\n' "$1"; }
bad()  { printf 'FAIL %s\n' "$1"; fail=1; }
skip() { printf 'skip %s\n' "$1"; }

COSET_BIN=${COSET_BIN:-$(command -v coset 2>/dev/null || true)}
[ -x "${COSET_BIN:-}" ] || COSET_BIN=$(cd "$(dirname "$0")/../.." 2>/dev/null && pwd)/bin/coset
[ -x "$COSET_BIN" ] || { skip "coset is not installed on this machine"; exit 0; }
ROOT=$(cd "$(dirname "$(readlink -f "$COSET_BIN")")/.." && pwd)
LMOD_INIT=${LMOD_INIT:-/usr/share/lmod/lmod/init/bash}
LMOD_CMD_PATH=${LMOD_CMD_PATH:-/usr/share/lmod/lmod/libexec/lmod}
[ -r "$LMOD_INIT" ] && [ -x "$LMOD_CMD_PATH" ] || { skip "Lmod is not installed on this machine"; exit 0; }
[ -r "$ROOT/shell/init.bash" ] || { bad "no shell adapter at $ROOT/shell/init.bash"; exit 1; }

U=$(id -un)
mkdir -p "$S/work/demo" "$S/modules" "$S/bin-a" "$S/bin-b" "$S/shared"
module() {  # module <name/version> <category> [bin folder providing mytool]
  mkdir -p "$S/modules/${1%%/*}"
  { printf 'whatis("Category: %s")\n' "$2"; [ -n "${3:-}" ] && printf 'prepend_path("PATH", "%s")\n' "$3"; } > "$S/modules/$1.lua"
}
module gcc/12.2 compiler;        module gcc/13.3 compiler
module cmake/3.30 toolchain;     module simtool/20.1 application;  module simtool/21.1 application
module pdk-demo/1.0 application; module suite-team/5 application
module x/1 application; module pdk-x/1 application; module suite-x/1 application
module toola/1.0 toolchain "$S/bin-a"; module toolb/1.0 application "$S/bin-b"
for x in a b; do printf '#!/bin/sh\necho tool-%s\n' "$x" > "$S/bin-$x/mytool"; chmod +x "$S/bin-$x/mytool"; done

run() {
  env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TERM=dumb COSET_COLOR=never \
    COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" \
    COSET_SHARED_REGISTRY="$S/shared" COSET_GROUP="$(id -gn)" MODULEPATH="$S/modules" \
    bash --noprofile --norc -c "
      export LMOD_CMD=$LMOD_CMD_PATH LMOD_ALLOW_ROOT_USE=yes
      . $LMOD_INIT
      . $ROOT/shell/init.bash
      cd \$HOME
      $1" 2>&1
}
has() { grep -qF -- "$2" <<<"$1"; }

run "coset --version" | grep -q '^coset ' || { bad "coset --version"; exit 1; }
run "coset create demo --root $S/work/demo" >/dev/null

out=$(run "coset avail")
has "$out" "Compilers (1)" && has "$out" "Toolchains (2)" && has "$out" "Applications (7)" && ok "coset avail groups the modules by category" || bad "coset avail: $out"
has "$out" "13.3*" && ok "the default version is marked with *" || bad "default marker: $out"
out=$(run "coset avail compiler")
has "$out" "gcc" && ! has "$out" "simtool" && ok "coset avail compiler lists only that category" || bad "coset avail compiler: $out"
out=$(run "coset use --list")
has "$out" "You can use" && has "$out" "cmake" && ok "coset use --list shows what you may add" || bad "coset use --list: $out"
out=$(run "coset catalog")
has "$out" '"schema": 2' && has "$out" '"allowed": true' && ok "coset catalog is JSON with allowed" || bad "coset catalog: $out"

out=$(run "coset use --env demo gcc cmake simtool/20.1; coset use --env demo")
has "$out" "Added simtool/20.1 (application) to demo" && has "$out" "demo uses 3 modules" && ok "coset use adds by name and by name/version" || bad "coset use: $out"
has "$out" "It takes effect the next time demo is activated" && ok "an inactive project is not reloaded" || bad "inactive wording: $out"
out=$(run "coset use --env demo gcc/12.2")
has "$out" "Replaced gcc with gcc/12.2 (same module)" && ok "the same module is replaced, not duplicated" || bad "replace: $out"
out=$(run "coset use --env demo team pdk-demo; coset use --env demo")
has "$out" "suite-team" && has "$out" "pdk-demo" && ok "a bare name finds suite-<name>; a full name works" || bad "suite/pdk lookup: $out"
out=$(run "coset use --env demo zzz; echo rc=\$?")
has "$out" "no module matches 'zzz'" && has "$out" "rc=2" && ok "an unknown name is an error, not a guess" || bad "unknown name: $out"
out=$(run "coset unuse --env demo cmake; coset use --env demo")
has "$out" "Removed cmake from demo" && ! grep -q "^cmake " <<<"$out" && ok "coset unuse removes it" || bad "unuse: $out"

# The low-level form edits the list only; an active project needs coset reload.
run "coset unuse --env demo gcc simtool suite-team pdk-demo" >/dev/null
out=$(run "coset module add toolchain toola/1.0 --env demo; coset module add application toolb/1.0 --env demo; coset module list application --env demo")
has "$out" "Added 'toolb/1.0' to 'demo' application modules" && has "$out" "toolb/1.0" && ok "coset module add and list" || bad "module add: $out"
out=$(run "coset activate demo >/dev/null; mytool; coset module add compiler gcc/13.3 --env demo >/dev/null; echo before=\$(module list 2>&1 | grep -c gcc); coset reload >/dev/null; echo after=\$(module list 2>&1 | grep -c gcc); coset deactivate >/dev/null")
has "$out" "tool-b" && ok "the application's command beats the toolchain's on PATH (loaded last, found first)" || bad "PATH order: $out"
has "$out" "before=0" && has "$out" "after=1" && ok "coset module add does not reload; coset reload applies it" || bad "reload: $out"
out=$(run "coset use --env demo gcc/12.2 >/dev/null; coset activate demo >/dev/null; coset use --env demo gcc/13.3; coset deactivate >/dev/null")
has "$out" "updated in this shell" && ok "coset use reloads the active project by itself" || bad "use reload: $out"
out=$(run "coset module remove application toolb/1.0 --env demo; coset module remove application toolb/1.0 --env demo; echo rc=\$?")
has "$out" "Removed 'toolb/1.0'" && has "$out" "rc=2" && ok "coset module remove, and removing what is not there is an error" || bad "module remove: $out"
out=$(run "coset use --env demo project/x; echo rc=\$?")
has "$out" "no module matches 'project'" && has "$out" "rc=2" && ok "the project/ namespace cannot be added" || bad "project/ namespace: $out"
out=$(run "coset use --env demo x; echo rc=\$?")
has "$out" "'x' matches several modules (x, pdk-x, suite-x)" && has "$out" "rc=2" && ok "x, pdk-x and suite-x together are ambiguous, never a guess" || bad "ambiguity: $out"

# A private environment of the same name hides the shared one for the person who made it.
run "coset create twin --shared --root $S/work/demo" >/dev/null
mkdir -p "$S/.coset/envs/twin"; sed 's/^description = .*/description = "private copy"/' "$S/shared/twin/project.toml" > "$S/.coset/envs/twin/project.toml"
out=$(run "coset info --env twin | grep -E '^(Description|Scope)'")
has "$out" "private" && ok "a private environment of the same name wins; info says Scope: private" || bad "shadowing: $out"

[ "$fail" = 0 ] && echo "ALL OK" || { echo "FAILURES"; exit 1; }
