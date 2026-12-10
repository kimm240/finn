#!/usr/bin/env python3
"""Pack RF fixture inputs and verify board runner output. No device access."""
import argparse
import json
from pathlib import Path
import struct

parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=['pack', 'check'])
parser.add_argument('--fixtures', default='fixtures.txt')
parser.add_argument('--input', default='board_inputs.bin')
parser.add_argument('--output', default='board_outputs.bin')
parser.add_argument('--count', type=int, default=5)
args = parser.parse_args()
if not 1 <= args.count <= 128:
    parser.error('count must be 1..128')
data = [int(x) for x in Path(args.fixtures).read_text().split()]
if len(data) < args.count * 267:
    raise SystemExit('not enough complete fixture records')
records = [data[i * 267:(i + 1) * 267] for i in range(args.count)]
if any(not -128 <= x <= 127 for r in records for x in r[:256]):
    raise SystemExit('input outside int8 range')
if args.mode == 'pack':
    Path(args.input).write_bytes(struct.pack(f'<{args.count*256}b', *(x for r in records for x in r[:256])))
    print(json.dumps({'inputs': args.count, 'bytes': args.count * 256}))
else:
    raw = Path(args.output).read_bytes()
    if len(raw) != args.count * 48:
        raise SystemExit(f'bad output length {len(raw)}, expected {args.count * 48}')
    values = struct.unpack(f'<{args.count*12}i', raw)
    mismatches = []
    cycles = []
    for k, record in enumerate(records):
        cycles.append(values[k*12+11] & 0xffffffff)
        for j in range(11):
            got, expected = values[k*12+j], record[256+j]
            if got != expected:
                mismatches.append({'sample': k, 'output': j, 'got': got, 'expected': expected})
    print(json.dumps({'samples': args.count, 'compared_outputs': args.count*11,
                      'mismatches': mismatches, 'wrapper_cycles': cycles}, indent=2))
    if mismatches:
        raise SystemExit(1)
