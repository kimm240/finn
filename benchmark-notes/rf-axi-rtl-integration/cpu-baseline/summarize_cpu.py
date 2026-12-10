#!/usr/bin/env python3
"""Summarize the two checked board CPU batches; preserve raw counters."""
import json
from pathlib import Path
import re
import statistics

paths = [Path('check128_flags.json'), Path('check92_flags.json')]
batches = [json.loads(p.read_text()) for p in paths]
if [d['offset'] for d in batches] != [0, 128] or [d['samples'] for d in batches] != [128, 92]:
    raise SystemExit('unexpected sample ranges')
if any(d['mismatches'] or not d['all_cpu_phase_counts_nonzero'] for d in batches):
    raise SystemExit('incorrect result or unusable timing counter')
for filename in ['xsdb128_flags.log', 'xsdb92_flags.log']:
    match = re.search(r'RUNNER_CONTROL_REGISTERS (\d+) (\d+)', Path(filename).read_text())
    if not match or tuple(map(int, match.groups())) != (0x08c50078, 0x41093001):
        raise SystemExit(f'unexpected or missing control registers: {filename}')
rows = [r for d in batches for r in d['cpu_phase_cycles_input_compute_output']]
def summary(values):
    values = sorted(values)
    return {'min': min(values), 'median': statistics.median(values),
            'p95_nearest_rank': values[(95*len(values)+99)//100-1], 'max': max(values)}
result = {
    'samples': len(rows), 'compared_outputs': sum(d['compared_outputs'] for d in batches),
    'mismatches': 0, 'configured_cpu_mhz': 650,
    'clock_basis': 'PS block design PCW_APU_PERIPHERAL_FREQMHZ, not independently measured',
    'sctlr': '0x08c50078', 'pmcr': '0x41093001',
    'mmu_enabled': False, 'data_cache_enabled': False, 'instruction_cache_enabled': False,
    'pmu_cycle_counter_divide_by_64': False,
    'scope': 'bare-metal ARM input copy, full integer RF CPU kernel, output copy; excludes host JTAG',
    'input_cycles': summary([r[0] for r in rows]),
    'kernel_cycles': summary([r[1] for r in rows]),
    'output_cycles': summary([r[2] for r in rows]),
    'combined_cycles': summary([sum(r) for r in rows]),
}
result['nominal_kernel_median_ms'] = result['kernel_cycles']['median'] / 650000
Path('cpu_summary.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
