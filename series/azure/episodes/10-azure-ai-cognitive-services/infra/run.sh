#!/usr/bin/env bash
# Runs the triage app against the deployed resource with the identity of the signed-in Azure CLI user.
# Usage: infra/run.sh [extra SupportTriage arguments]      e.g.  infra/run.sh --dry-run
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
export LANGUAGE_ENDPOINT=${LANGUAGE_ENDPOINT:-$(cat "$HOME/.contoso-ai/endpoint")}
APP=(dotnet run --project "$HERE/../src/SupportTriage" -c Release --)

# Two filters for the terminal. The service's "permission denied" message names the signed-in principal (an e-mail
# address or an object ID): it is replaced by <signed-in user>. And a line longer than $1 columns is folded at the last
# space that fits (when there is none, as at the start of a JSON line, after the last comma that fits).
for_terminal() {
  sed -E 's/principal `[^`]*`/principal `<signed-in user>`/' | awk -v w="$1" '{
    sub(/\r$/, ""); s = $0
    while (length(s) > w) {
      cut = 0
      for (i = w; i > 0 && !cut; i--) if (substr(s, i, 1) == " ") cut = i
      for (i = w; i > 0 && !cut; i--) if (substr(s, i, 1) == ",") cut = i
      if (!cut) cut = w
      print substr(s, 1, cut); s = substr(s, cut + 1)
    }
    print s
  }'
}

if [ -z "${TRIAGE_WRAP:-}" ]; then
  # Standard output (the JSON lines) is passed on untouched; only standard error is filtered. The exit code is the app's.
  exec 3>&1
  "${APP[@]}" "$@" 2>&1 1>&3 3>&- | for_terminal 155 >&2
else
  # TRIAGE_WRAP=<columns> is for reading on a screen (the screen recorder sets it): the JSON lines are folded as well,
  # so no line is cut in the middle of a word, and what the app wrote on standard error comes after them: on standard
  # output when the run succeeded (the usage line is not an error), on standard error when it failed. Same exit code.
  ERR=$(mktemp)
  trap 'rm -f "$ERR"' EXIT
  CODE=0
  "${APP[@]}" "$@" 2>"$ERR" | for_terminal "$TRIAGE_WRAP" || CODE=$?
  if [ "$CODE" -eq 0 ]; then for_terminal "$TRIAGE_WRAP" <"$ERR"; else for_terminal "$TRIAGE_WRAP" <"$ERR" >&2; fi
  exit "$CODE"
fi
