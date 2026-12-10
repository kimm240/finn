#!/usr/bin/env python3
"""Run one benchmark stage and persist explicit wall/CPU timing evidence."""
import argparse
import datetime
import json
import os
from pathlib import Path
import resource
import socket
import subprocess
import sys
import time

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def write_record(path, data):
    temp = path.with_name(path.name + '.tmp.' + str(os.getpid()))
    temp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(temp, path)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run-id', required=True)
parser.add_argument('--stage', required=True)
parser.add_argument('--record', required=True, type=Path)
parser.add_argument('--log', required=True, type=Path)
parser.add_argument('--cwd', default='.', type=Path)
parser.add_argument('command', nargs=argparse.REMAINDER)
args = parser.parse_args()
cmd = args.command[1:] if args.command and args.command[0] == '--' else args.command
if not cmd:
    parser.error('a command after -- is required')
if args.record.exists() or args.log.exists():
    parser.error('record and log must not already exist')
cwd = args.cwd.resolve(strict=True)
args.record.parent.mkdir(parents=True, exist_ok=True)
args.log.parent.mkdir(parents=True, exist_ok=True)
record = {'schema_version': 1, 'run_id': args.run_id, 'stage': args.stage,
          'host': socket.gethostname(), 'cwd': str(cwd), 'argv': cmd,
          'scope': 'one commanded stage; excludes preparation before wrapper starts',
          'state': 'starting', 'wrapper_pid': os.getpid(), 'start_utc': utc()}
start = time.monotonic_ns()
before = resource.getrusage(resource.RUSAGE_CHILDREN)
write_record(args.record, record)
try:
    with args.log.open('xb') as log:
        child = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=subprocess.STDOUT)
        record.update(state='running', child_pid=child.pid, child_start_utc=utc())
        write_record(args.record, record)
        rc = child.wait()
except Exception as exc:
    rc = 127
    record['error'] = repr(exc)
end = time.monotonic_ns()
after = resource.getrusage(resource.RUSAGE_CHILDREN)
record.update(state='completed' if rc == 0 else 'failed', exit_code=rc, end_utc=utc(),
              wall_seconds=(end-start)/1e9,
              child_user_cpu_seconds=after.ru_utime-before.ru_utime,
              child_system_cpu_seconds=after.ru_stime-before.ru_stime)
write_record(args.record, record)
print(json.dumps(record))
sys.exit(rc if 0 <= rc <= 255 else 1)
