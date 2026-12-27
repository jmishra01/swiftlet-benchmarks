#!/usr/bin/env bash
# Download the ANTLR tool jar if it is missing, then run compare.py.
#
#     ./run.sh                          same options as compare.py
#     ./run.sh --rounds 1 --seconds 0.1
#
# Set PYTHON to use another interpreter, or ANTLR_JAR to use another jar.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
version="4.13.2"
sha256="eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76"

if [[ -z "${ANTLR_JAR:-}" ]]; then
    ANTLR_JAR="$here/antlr-$version-complete.jar"
    if [[ ! -f "$ANTLR_JAR" ]]; then
        echo "Downloading ANTLR $version..." >&2
        # Use a temporary name, so that a failed download is never taken for the jar.
        partial="$ANTLR_JAR.part"
        trap 'rm -f "$partial"' EXIT
        curl -fsSL -o "$partial" "https://www.antlr.org/download/antlr-$version-complete.jar"
        echo "$sha256  $partial" | shasum -a 256 -c - >/dev/null
        mv "$partial" "$ANTLR_JAR"
    fi
fi
export ANTLR_JAR

"${PYTHON:-python3}" "$here/compare.py" "$@"
