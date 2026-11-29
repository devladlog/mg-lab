#!/usr/bin/env bash
# The "obvious" cleanup: take the December rebate off before VAT. Looks harmless. --undo restores the file.
set -o errexit -o nounset
f=Contoso.Billing/Refactored/InvoiceCalculator.cs
if [[ ${1:-} == --undo ]]; then
  cp "$f.orig" "$f" && rm "$f.orig" && printf 'restored %s\n' "$f"
  exit 0
fi
cp "$f" "$f.orig"
perl -0pi -e 's/(        var vatAmount = .*?\n)(.*?)(        if \(request\.Date\.Month == 12 && request\.Tier != Tier\.Staff\)\n            net -= DecemberRebate;\n)/$3$1$2/s' "$f"
grep -n -A1 'Month == 12' "$f"
grep -n 'var vatAmount' "$f"
