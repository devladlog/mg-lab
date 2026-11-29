#!/usr/bin/env bash
# Print line and branch coverage per class of Contoso.Billing from a Cobertura file (default: the xUnit project's last run).
file="${1:-ContosoBilling.XunitTests/bin/Debug/net10.0/TestResults/coverage.xml}"
grep -o '<class line-rate="[0-9.]*" branch-rate="[0-9.]*" complexity="[0-9]*" name="Contoso\.Billing\.[A-Za-z]*"' "$file" |
  sed -E 's/.*line-rate="([0-9.]*)" branch-rate="([0-9.]*)".*name="Contoso\.Billing\.([A-Za-z]*)"/\3 \1 \2/' |
  sort -u | awk '{ printf "%-24s lines %5.1f %%   branches %5.1f %%\n", $1, $2 * 100, $3 * 100 }'
