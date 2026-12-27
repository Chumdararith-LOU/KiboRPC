#!/bin/sh
# Run the batch command as printed in the notes, then our fix, on a stand-in dry_run.
set -e
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/d/tests"; cd "$T"
cat > d/tests/dry_run.py <<'PY'
import sys
if '--boom' in sys.argv: raise SystemExit(1)
print('RESULT', ' '.join(sys.argv[2:])); print('HOLDS x'); print('CONTACTS 0')
PY
printed='cd $0 && python3 -I tests/dry_run.py REPO $2 $3 2 --quiet --kpr --weblag $4 $5 | grep -E "RESULT|HOLDS|CONTACTS" | tr "\n" " " | sed "s|^|$1 |"; echo'
fixed='cd "$1" || exit 1
label=$2 level=$3 seed=$4; shift 4
line=$(python3 -I tests/dry_run.py REPO "$level" "$seed" 2 --quiet --kpr --weblag "$@" 2>/dev/null |
  grep -E "RESULT|HOLDS|CONTACTS" | tr "\n" " ")
printf "%s %s\n" "$label" "${line:-FAILED}"'

echo "d run1 hard 3 --gravity --gstart=545 --nocontact" > one.txt
xargs -L 1 sh -c "$printed" < one.txt | grep -q -- --nocontact && { echo "unexpected: flag kept"; exit 1; }
echo "d run2 hard 3 --boom" > one.txt
test -z "$(xargs -L 1 sh -c "$printed" < one.txt 2>/dev/null)" || { echo "unexpected: label kept"; exit 1; }
for i in $(seq 1 400); do echo "d job$i hard $i --a --b --c"; done > jobs.txt
merged=$(xargs -P 8 -L 1 sh -c "$printed" < jobs.txt | grep -cvE '^job[0-9]+ RESULT .* HOLDS x CONTACTS 0 $' || true)
echo "printed command: third flag dropped, crashed run unlabelled, $merged of 400 lines merged or empty (varies)"
xargs -P 8 -L 1 sh -c "$fixed" job < jobs.txt > out.txt
good=$(grep -cE '^job[0-9]+ RESULT .* --a --b --c HOLDS x CONTACTS 0 $' out.txt)
test "$good" = 400 && test "$(wc -l < out.txt)" = 400
echo "d run3 hard 3 --boom" | xargs -L 1 sh -c "$fixed" job | grep -qx "run3 FAILED"
# the duty command
printf '%s\n' "1.0,/krpc_user,0.975,0.2,0,0,0,0,0,0" "2.0,/krpc_user,0.10,1.0,1.0,1.0,1.0,0,0,0" "3.0,/krpc_user,9.7e-05,0,0,0,0,0,0,0" > duty.csv
sort -t, -k3 -r duty.csv | head -1 | grep -q '^3.0,'
test "$(awk -F, '{for (i = 3; i <= 10; i++) if ($i + 0 > peak) peak = $i + 0} END {print peak}' duty.csv)" = 1
echo "PASS: fixed runner kept 400 of 400 lines; sort puts 9.7e-05 first, awk finds the true peak."
