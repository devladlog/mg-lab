#!/usr/bin/env bash
# The same service without the SDK: one language detection call with a bearer token from the Azure CLI, and the same call
# with a made-up key header, to show what "key access disabled" looks like on the wire.
# Usage: infra/rest-check.sh
set -euo pipefail
ENDPOINT=${LANGUAGE_ENDPOINT:-$(cat "$HOME/.contoso-ai/endpoint")}
ENDPOINT=${ENDPOINT%/}
URL="$ENDPOINT/language/:analyze-text?api-version=2023-04-01"
BODY='{"kind":"LanguageDetection","analysisInput":{"documents":[{"id":"1","text":"Boa tarde, a minha encomenda chegou partida."}]}}'

# One POST with the extra header given: prints the answer (indented by jq when it is JSON) and then the HTTP status.
# For the terminal, as in run.sh: a principal named in a "permission denied" message becomes <signed-in user>, and a line
# longer than 155 columns (or TRIAGE_WRAP) is folded at a space.
call() {
  local out code
  out=$(mktemp)
  code=$(curl -sS -o "$out" -w '%{http_code}' -X POST "$URL" -H "Content-Type: application/json" -d "$BODY" "$@")
  { jq . "$out" 2>/dev/null || { cat "$out"; echo; }; } \
    | sed -E 's/principal `[^`]*`/principal `<signed-in user>`/' | fold -s -w "${TRIAGE_WRAP:-155}"
  echo "HTTP $code"
  rm -f "$out"
}

echo "== with an Entra ID token (az account get-access-token --resource https://cognitiveservices.azure.com)"
TOKEN=$(az account get-access-token --resource https://cognitiveservices.azure.com --query accessToken -o tsv)
call -H "Authorization: Bearer $TOKEN"

echo "== with a key header (key access is disabled, so any key must be refused)"
call -H "Ocp-Apim-Subscription-Key: 00000000000000000000000000000000"
