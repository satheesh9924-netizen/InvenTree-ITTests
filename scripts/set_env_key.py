"""Set KEY=VALUE in a .env file: replace an active or commented line, otherwise append."""
import re
import sys

path, key, value = sys.argv[1:4]
lines = open(path, encoding="utf-8").read().splitlines()
pattern = re.compile(rf"^\s*#?\s*{re.escape(key)}\s*=")
done = False
for i, line in enumerate(lines):
    if pattern.match(line):
        lines[i] = f"{key}={value}"
        done = True
        break
if not done:
    lines.append(f"{key}={value}")
open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
