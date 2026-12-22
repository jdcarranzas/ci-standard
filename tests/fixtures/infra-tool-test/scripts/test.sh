#!/usr/bin/env bash
# Writes two JUnit files and reports/junit.xml, which merges them (as keycloak-e2e does). The second suite has a known
# defect marked as skipped (an expected failure): infra.yml must not count it as a passing test.
set -euo pipefail
mkdir -p reports
got=$(bash scripts/render.sh config/settings.json)
want=$(cat tests/want.txt)
status=0
failure=""
if [ "$got" != "$want" ]; then
  status=1
  failure="<failure message=\"render: got $got, want $want\"/>"
fi
a="<testsuite name=\"render\" tests=\"2\" failures=\"$status\" skipped=\"0\"><testcase name=\"renders replicas\">$failure</testcase><testcase name=\"config is not empty\"/></testsuite>"
b='<testsuite name="known" tests="2" failures="0" skipped="1"><testcase name="passes"/><testcase name="known defect"><skipped message="expected failure"/></testcase></testsuite>'
printf '%s\n' "$a" > reports/junit-a.xml
printf '%s\n' "$b" > reports/junit-b.xml
printf '<testsuites>%s%s</testsuites>\n' "$a" "$b" > reports/junit.xml
exit "$status"
