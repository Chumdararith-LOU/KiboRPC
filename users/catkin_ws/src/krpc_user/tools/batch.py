"""Run shell jobs in parallel. Job file lines: tag|command (run in the kibo folder). Prints 'tag RESULT ...' lines."""
import subprocess, sys
from multiprocessing.pool import ThreadPool
jobs = [l.rstrip("\n").split("|", 1) for l in open(sys.argv[1]) if l.strip()]
def run(j):
    tag, cmd = j
    out = subprocess.run(cmd, shell=True, cwd="/home/claude/kibo", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True).stdout
    res = [l for l in out.splitlines() if l.startswith("RESULT")]
    return ["%s %s" % (tag, l) for l in res] or ["%s FAILED %s" % (tag, out[-400:].replace("\n", " | "))]
for lines in ThreadPool(int(sys.argv[2]) if len(sys.argv) > 2 else 2).imap(run, jobs):
    for l in lines:
        print(l); sys.stdout.flush()
