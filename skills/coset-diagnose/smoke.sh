#!/usr/bin/env bash
# Smoke test of skills/coset-diagnose/SKILL.md: runs its commands with the real coset and real Lmod, in a scratch HOME and registry,
# with an INVENTED module (gcc) in a scratch module folder. Writes only inside the scratch folder, needs no sudo, takes a few seconds.
#   COSET_BIN=/path/to/bin/coset bash skills/coset-diagnose/smoke.sh      (default: `coset` on PATH, else this checkout)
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
LMOD_INIT=${LMOD_INIT:-/usr/share/lmod/lmod/init/bash}
LMOD_CMD_PATH=${LMOD_CMD_PATH:-/usr/share/lmod/lmod/libexec/lmod}
[ -r "$LMOD_INIT" ] && [ -x "$LMOD_CMD_PATH" ] || { skip "Lmod is not installed on this machine"; exit 0; }
[ -r "$ROOT/shell/init.bash" ] || { bad "no shell adapter at $ROOT/shell/init.bash"; exit 1; }

U=$(id -un)
mkdir -p "$S/work/demo" "$S/modules/gcc"
printf 'whatis("Category: compiler")\n' > "$S/modules/gcc/13.3.lua"

run() {
  env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TERM=dumb COSET_COLOR=never \
    COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" MODULEPATH="$S/modules" \
    bash --noprofile --norc -c "
      export LMOD_CMD=$LMOD_CMD_PATH LMOD_ALLOW_ROOT_USE=yes
      . $LMOD_INIT
      . $ROOT/shell/init.bash
      cd \$HOME
      $1" 2>&1
}
plain() { env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin COSET_COLOR=never COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" "$COSET_BIN" "$@" 2>&1; }
has() { grep -qF -- "$2" <<<"$1"; }

run "coset --version" | grep -q '^coset ' || { bad "coset --version"; exit 1; }
run "coset create demo --root $S/work/demo; coset use --env demo gcc/13.3" >/dev/null

out=$(run "coset current; echo rc=\$?; coset status; echo rc=\$?")
has "$out" "rc=1" && has "$out" "No project active." && ok "nothing active: current exits 1, status says so" || bad "idle: $out"

out=$(run "coset info --env demo; coset list; coset env show demo; coset env list")
has "$out" "Project environment: demo" && has "$out" "demo  private" && has "$out" "Compiler modules     gcc/13.3" && ok "info and list read the record" || bad "info/list: $out"
has "$out" "Modulefile:" && has "$out" "project/demo  current" && ok "env show and env list (the generated module is current)" || bad "env: $out"
run "coset create fresh --root $S/work/demo" >/dev/null
has "$(run "coset env list")" "project/fresh  missing" && ok "a module not generated yet is 'missing'" || bad "env list missing"

out=$(run "coset activate demo >/dev/null; coset env list | grep '^demo'; coset status; echo rc=\$?; coset current")
has "$out" "current" && has "$out" "State:        consistent" && has "$out" "rc=0" && ok "an active project is consistent and its module is current" || bad "active: $out"

out=$(run "coset activate demo >/dev/null; module unload gcc/13.3 >/dev/null 2>&1; coset status; echo rc=\$?")
has "$out" "drift: missing modules: gcc/13.3" && has "$out" "rc=2" && ok "a module unloaded by hand is drift, exit 2" || bad "module drift: $out"
out=$(run "coset activate demo >/dev/null; module unload gcc/13.3 >/dev/null 2>&1; coset reload >/dev/null 2>&1; coset status | grep State; module list 2>&1 | grep -c gcc; coset deactivate")
has "$out" "State:        consistent" && has "$out" "deactivated" && ok "coset reload repairs it" || bad "reload repair: $out"
out=$(run "coset activate demo >/dev/null; module unload gcc/13.3 >/dev/null 2>&1; coset deactivate; echo rc=\$?; coset current; echo cur=\$?")
has "$out" "rc=0" && has "$out" "cur=1" && ok "deactivate still works with module drift" || bad "deactivate with drift: $out"

out=$(run "coset doctor; echo rc=\$?")
has "$out" "ok   shell adapter      loaded (bash)" && has "$out" "ok   Lmod" && has "$out" "ok   module function    available" && ok "doctor sees the adapter, Lmod and the module function" || bad "doctor: $out"
has "$out" "ok   metadata           2 project(s) valid" && ok "doctor counts valid records" || bad "doctor metadata: $out"
out=$(plain doctor; echo rc=$?)
has "$out" "FAIL shell adapter      not loaded; run \`coset init\`" && has "$out" "rc=1" && ok "outside the adapter doctor fails the first check and exits 1" || bad "plain doctor: $out"

out=$(plain activate demo); has "$out" "activate must run through the shell integration" && ok "bin/coset cannot activate; it points at coset init" || bad "plain activate: $out"
out=$(plain reload); has "$out" "reload must run through the shell integration" && ok "nor can it reload" || bad "plain reload: $out"
out=$(plain info --env nosuch); has "$out" "unknown project 'nosuch' (searched:" && ok "an unknown name says where it searched" || bad "unknown: $out"

chmod 666 "$S/.coset/envs/demo/project.toml"
out=$(plain list; plain info --env demo)
has "$out" "skipped invalid environment" && has "$out" "is world-writable; refusing to load it" && ok "a world-writable record is refused and named" || bad "world-writable: $out"
chmod 600 "$S/.coset/envs/demo/project.toml"
has "$(plain info --env demo)" "Project environment: demo" && ok "chmod go-w repairs it" || bad "chmod repair"

# the former name: data left in ~/.proj is found, copied on request, and never touched
env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin COSET_COLOR=never COSET_HOME="$S/.proj" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" "$COSET_BIN" create old --root "$S/work/demo" >/dev/null 2>&1
before=$(cd "$S/.proj" && find . -type f -exec sha256sum {} + | sort)
out=$(plain doctor)
has "$out" "former name" && has "$out" "run \`coset migrate\`" && ok "doctor names data of the former name" || bad "doctor former name: $out"
out=$(plain migrate)
has "$out" "dry run" && has "$out" "$S/.coset/envs/old/project.toml" && ok "migrate is a dry run by default" || bad "migrate dry run: $out"
[ ! -e "$S/.coset/envs/old" ] && ok "the dry run wrote nothing" || bad "dry run wrote"
plain migrate --apply >/dev/null
plain list | grep -Eq '^old +private' && ok "migrate --apply copies the environment" || bad "migrated list"
[ "$before" = "$(cd "$S/.proj" && find . -type f -exec sha256sum {} + | sort)" ] && ok "the old data is untouched" || bad "old data changed"
has "$(plain migrate --apply)" "nothing to migrate" && ok "a second run changes nothing" || bad "second migrate"
plain migrate --rollback >/dev/null
[ ! -e "$S/.coset/envs/old" ] && ok "--rollback removes what it copied" || bad "rollback"

[ "$fail" = 0 ] && echo "ALL OK" || { echo "FAILURES"; exit 1; }
