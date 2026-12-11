from pathlib import Path
import json, statistics, struct, sys
p = Path(__file__).resolve().parent
rf = p.parent
run = json.loads((p/'result.json').read_text())
if len(sys.argv) != 2 or sys.argv[1] not in ('partial', 'final'):
    raise SystemExit('usage: summarize_comparison.py partial|final')
mode = sys.argv[1]
if mode == 'final' and (run['state'] != 'completed' or run['samples_completed'] != 4400):
    raise SystemExit('full run not completed')
n = run['samples_completed']
if n <= 0: raise SystemExit('no completed inputs')
def load_batches(folder, suffix):
    return b''.join(f.read_bytes() for f in sorted(folder.glob('batch_*.'+suffix+'.bin')))
arm_input = load_batches(p,'input')[:n*256]
arm_bytes = load_batches(p,'output')
assert len(arm_bytes) >= n*48
arm = list(struct.iter_unpack('<12i', arm_bytes[:n*48]))
def stats(values):
    s=sorted(values)
    return {'min_cycles':s[0], 'median_cycles':statistics.median(s),
            'p95_nearest_rank_cycles':s[(95*len(s)+99)//100-1], 'max_cycles':s[-1],
            'median_nominal_ms_650MHz':statistics.median(s)/650000}
out={'scope':'same first %d RadioML frames and quantized model on Arty Z7' % n,
     'state':'complete' if mode=='final' else 'partial', 'samples':n,
     'caveats':['CPU inference excludes input/output copies; FPGA includes AXI writes, polling and reads',
                'bare-metal CPU caches and MMU disabled; OCM, configured 650 MHz, PMU and clock not independently calibrated',
                'JTAG and preprocessing excluded; implementation architectures and interfaces differ',
                'CPU performance is not an optimized Linux baseline'],
     'results': {'ARM': {'timing':stats([row[11]&0xffffffff for row in arm])}}}
for name,folder in [('FINN','zynq7_finn_fresh4400_20261211'),
                    ('direct HLS','zynq7_hls_fresh4400_20261211'),
                    ('direct RTL','zynq7_rtl_fresh4400_20261211')]:
    target=rf/folder
    target_input=load_batches(target,'input')[:n*256]
    assert arm_input == target_input and len(arm_input)==n*256
    data=load_batches(target,'output')
    board=list(struct.iter_unpack('<15i',data))[:n]
    assert len(board)==n
    matched=sum(x==y for a,b in zip(arm,board) for x,y in zip(a[:11],b[:11]))
    assert matched==n*11, (name,matched,n*11)
    out['results'][name]={'matched_scores_vs_ARM':matched,
                          'timing':stats([sum(row[12:15]) for row in board])}
file=p/('comparison_'+mode+'.json')
file.write_text(json.dumps(out,indent=2)+chr(10))
print(json.dumps(out,indent=2))
