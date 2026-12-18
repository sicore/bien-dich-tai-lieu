#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
repo=repos/sicore/bien-dich-tai-lieu
branch=sgk-audit-10956a3
check_rules() {
  gh api "$repo/rules/branches/$branch" --jq 'map(.type)|contains(["deletion","non_fast_forward"])'
}
if [ "$(check_rules)" = true ]; then
  echo 'Audit branch protected'
  exit 0
fi
if [ "${1:-}" != --apply ]; then
  echo 'Branch rules not verified' >&2
  exit 1
fi
python3 - <<'PY'
import json
with open('governance/branch-rules.json') as f:
    config=json.load(f)
if (config['conditions']!={'ref_name':{'include':['refs/heads/sgk-audit-10956a3'],'exclude':[]}}
    or config['target']!='branch' or config['enforcement']!='active'
    or config['rules']!=[{'type':'deletion'},{'type':'non_fast_forward'}]):
    raise SystemExit('Unexpected rules')
PY
gh api -X POST "$repo/rulesets" --input governance/branch-rules.json --silent
test "$(check_rules)" = true
