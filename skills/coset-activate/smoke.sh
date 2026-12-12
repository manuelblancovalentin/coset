#!/usr/bin/env bash
# Smoke test of skills/coset-activate/SKILL.md: runs the commands of the skill with the real coset and real Lmod, in a scratch HOME,
# scratch registry and an `env -i` shell. Writes only inside the scratch folder, needs no sudo, takes a few seconds.
#   COSET_BIN=/path/to/bin/coset bash skills/coset-activate/smoke.sh      (default: `coset` on PATH, else this checkout)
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
mkdir -p "$S/work/demo/$U" "$S/work/other"

# One clean shell per call: scratch HOME, no site configuration, nothing from this machine's coset.
run() {
  env -i HOME="$S" USER="$U" PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TERM=dumb \
    COSET_HOME="$S/.coset" COSET_CACHE_HOME="$S/cache" COSET_SITE_CONFIG="$S/no-site.toml" \
    bash --noprofile --norc -c "
      export LMOD_CMD=$LMOD_CMD_PATH LMOD_ALLOW_ROOT_USE=yes
      . $LMOD_INIT
      . $ROOT/shell/init.bash
      cd \$HOME
      $1" 2>&1
}
has() { grep -qF -- "$2" <<<"$1"; }

run "coset --version" | grep -q '^coset ' || { bad "coset --version"; exit 1; }
run "coset create demo --root $S/work/demo; coset create other --root $S/work/other" >/dev/null
RECORD_BEFORE=$(cat "$S/.coset/envs/demo/project.toml")

out=$(run "coset current; echo current-rc=\$?")
has "$out" "current-rc=1" && ok "coset current exits 1 when nothing is active" || bad "coset current when idle: $out"

out=$(run "coset activate demo; echo here=\$PWD; coset current; coset status | grep State; coset activate other; echo second-rc=\$?; coset deactivate; echo back=\$PWD; coset current; echo idle-rc=\$?")
has "$out" "here=$S/work/demo" && ok "activate lands in the project root" || bad "activate landing: $out"
has "$out" "State:        consistent" && ok "status says consistent" || bad "status: $out"
has "$out" "project 'demo' is already active; deactivate it first" && ok "a second project is refused while one is active" || bad "second activate: $out"
has "$out" "back=$S" && has "$out" "idle-rc=1" && ok "deactivate returns to the starting folder" || bad "deactivate: $out"

# Personal settings: written under the person's configuration, never in the project record.
out=$(run "coset config --env demo --mine 'behavior.activate_directory=\${project.root}/\${user}'; echo set-rc=\$?; coset config --env demo --mine behavior.activate_directory; coset activate demo >/dev/null; echo here=\$PWD; coset reload >/dev/null; echo reloaded=\$PWD; coset deactivate >/dev/null; echo back=\$PWD")
has "$out" "set-rc=0" && ok "--mine sets behavior.activate_directory" || bad "--mine set: $out"
has "$out" '${project.root}/${user}' && ok "--mine KEY prints the value" || bad "--mine print: $out"
has "$out" "here=$S/work/demo/$U" && ok "activation lands in <root>/<user>" || bad "activate_directory landing: $out"
has "$out" "reloaded=$S/work/demo/$U" && ok "coset reload keeps the folder" || bad "reload: $out"
has "$out" "back=$S" && ok "deactivate still returns to where you were" || bad "back: $out"
FILE="$S/.config/coset/projects/demo.toml"
[ -f "$FILE" ] && [ "$(stat -c %a "$FILE")" = 600 ] && ok "the setting is in ~/.config/coset/projects/demo.toml, mode 600" || bad "settings file missing or wrong mode: $(ls -l "$FILE" 2>&1)"
[ "$(cat "$S/.coset/envs/demo/project.toml")" = "$RECORD_BEFORE" ] && ok "the project record is unchanged" || bad "the record changed"
run "coset info --env demo" | grep -q "Your settings" && ok "coset info lists your settings" || bad "coset info lacks Your settings"

out=$(run "coset config --env demo --mine 'behavior.activate_directory=\${project.root}/nobody'; coset activate demo; echo missing=\$PWD; coset deactivate >/dev/null")
has "$out" "missing=$S/work/demo" && ok "a missing folder falls back to the root" || bad "missing folder: $out"
has "$out" "does not exist" && bad "the fallback was not silent without COSET_VERBOSE: $out" || ok "the fallback is silent without COSET_VERBOSE"
out=$(run "COSET_VERBOSE=1 coset activate demo; coset deactivate >/dev/null")
has "$out" "nobody does not exist or cannot be entered; using the project root" && ok "COSET_VERBOSE=1 says so" || bad "verbose line: $out"

out=$(run "coset config --env demo --mine 'behavior.activate_directory=work'; coset activate demo; echo rel=\$PWD; coset deactivate >/dev/null")
has "$out" "not an absolute path" && has "$out" "rel=$S/work/demo" && ok "a relative template says so and uses the root" || bad "relative template: $out"

out=$(run "coset config --env demo --mine behavior.change_directory=false; coset activate demo; echo stay=\$PWD; coset deactivate >/dev/null")
has "$out" "stay=$S" && ok "change_directory=false keeps the shell where it is" || bad "change_directory=false: $out"

run "coset config --env demo --mine --unset behavior.change_directory; coset config --env demo --mine --unset behavior.activate_directory" >/dev/null
[ ! -e "$FILE" ] && ok "--unset of the last key removes the file" || bad "--unset left $FILE"
out=$(run "coset config --env demo --mine --unset behavior.activate_directory; echo rc=\$?")
has "$out" "rc=2" && ok "unsetting what you never set is an error" || bad "unset of nothing: $out"
out=$(run "coset config --env demo --mine project.root=/x; echo rc=\$?")
has "$out" "is not a setting one person can change" && has "$out" "behavior.run_startup_hooks" && has "$out" "rc=2" && ok "other keys are refused with the list" || bad "refusal: $out"

out=$(run "coset config --env demo hooks.startup='[[\"sh\",\"-c\",\"cd /\"]]' >/dev/null; coset activate demo >/dev/null; echo hook=\$PWD; coset deactivate >/dev/null")
has "$out" "hook=$S/work/demo" && ok "a startup hook that runs cd / does not move the shell" || bad "hook cd: $out"

[ "$fail" = 0 ] && echo "ALL OK" || { echo "FAILURES"; exit 1; }
