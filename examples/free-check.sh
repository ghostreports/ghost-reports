#!/usr/bin/env bash
# One free Ghost Reports check (uses one of your 10 free checks). No key or sign-up.
set -euo pipefail
BASE="${GHOST_REPORTS_BASE:-https://ghostreports.com}"

curl -sS -D /dev/stderr "$BASE/v1/package?ecosystem=pypi&name=requests" \
  | { command -v jq >/dev/null && jq '{result, receipt_id: .receipt.receipt_id, answer_sha256: .receipt.answer_sha256, free_trial: .free_trial.remaining}' || cat; }
echo >&2
echo "Free checks left are in the X-Free-Checks-Remaining header above." >&2
