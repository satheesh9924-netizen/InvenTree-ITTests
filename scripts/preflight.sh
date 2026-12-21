#!/usr/bin/env bash
# Task 1 preflight: report tool versions. Installs nothing.
ok=1
check() { # name, command...
  local name="$1"; shift
  if out=$("$@" 2>&1 | head -n 1); then printf '%-16s %s\n' "$name" "$out"; else printf '%-16s MISSING\n' "$name"; ok=0; fi
}
check docker        docker --version
check "docker compose" docker compose version
if ! docker info >/dev/null 2>&1; then echo "docker daemon    NOT RUNNING (start Docker Desktop)"; ok=0; else echo "docker daemon    running"; fi
check java          java -version
check maven         mvn -v
check python        python3 --version
check curl          curl --version
if [ "$ok" = 1 ]; then echo "PREFLIGHT OK"; else echo "PREFLIGHT FAILED: fix the items above (see the install hints in docs/local-setup.md)"; exit 1; fi
