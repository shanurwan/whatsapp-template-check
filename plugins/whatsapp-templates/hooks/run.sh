#!/bin/sh
# Python is called python3 on most Macs and Linux machines, and python on Windows.
for p in python3 python; do
  if "$p" -c "import sys; sys.exit(sys.version_info < (3, 8))" </dev/null >/dev/null 2>&1; then
    exec "$p" "$(dirname "$0")/check_template.py"
  fi
done
echo "Blocked by a local check: it needs Python 3.8 or later, which was not found. The template was not checked. Tell the user." >&2
exit 2
