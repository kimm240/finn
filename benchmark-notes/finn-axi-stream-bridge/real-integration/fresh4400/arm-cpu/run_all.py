from pathlib import Path
import datetime, hashlib, json, os, statistics, struct, subprocess, time, traceback
p = Path(__file__).resolve().parent
rf = p.parent
board = rf / 'zynq7_finn_axi_retry_20261211'
prior = rf / 'zynq7_finn_fresh4400_20261211'
status = p / 'result.json'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save():
    t = status.with_suffix('.tmp')
    t.write_text(json.dumps(d, indent=2) + chr(10))
    os.replace(t, status)
d = {'state': 'running', 'start_utc': now(), 'samples_target': 4400,
     'samples_completed': 0, 'matched_scores': 0, 'batches': [],
     'scope': 'same quantized RF graph on physical Zynq Cortex-A9; input/output copies and JTAG excluded from PMU timing',
     'caveats': ['ARM 650MHz nominal; clock and PMU uncalibrated', 'bare-metal cache/MMU disabled; OCM input, weights and stack', 'shared host; per-batch wall includes programming and 10s watchdog']}
save()
try:
    inputs = b''.join(f.read_bytes() for f in sorted(prior.glob('batch_*.input.bin')))
    reference = [x[:11] for f in sorted(prior.glob('batch_*.output.bin')) for x in struct.iter_unpack('<15i', f.read_bytes())]
    assert len(inputs) == 4400*256 and len(reference) == 4400
    d['board_input_sha256'] = hashlib.sha256(inputs).hexdigest()
    d['runner_sha256'] = hashlib.sha256((p/'runner.elf').read_bytes()).hexdigest()
    t0 = time.monotonic()
    for off in range(0, 4400, 64):
        n = min(64, 4400-off)
        stem = 'batch_%04d_%03d' % (off, n)
        inp, out, log = (p/(stem+s) for s in ('.input.bin','.output.bin','.log'))
        inp.write_bytes(inputs[off*256:(off+n)*256])
        cmd = ['/tools/Xilinx/Vitis/2024.2/bin/xsdb', str(p/'run_board.tcl'),
               str(board/'vivado/rf_board.runs/impl_1/system_wrapper.bit'),
               str(board/'vivado/rf_board.gen/sources_1/bd/system/ip/system_ps_0/ps7_init.tcl'),
               str(p/'runner.elf'), str(inp), str(out), str(n)]
        begin = time.monotonic()
        with log.open('x') as f:
            proc = subprocess.run(cmd, cwd=p, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=60)
        wall = time.monotonic()-begin
        logtext = log.read_text(errors='replace')
        if proc.returncode != 0 or ('BOARD_TRANSFER_OK %d' % n) not in logtext:
            raise RuntimeError('board execution failed at %d (exit %d)' % (off,proc.returncode))
        assert 'RUNNER_CONTROL_REGISTERS 147128440 1091121153' in logtext, 'unexpected control registers'
        raw = out.read_bytes()
        assert len(raw) == n*48
        rows = list(struct.iter_unpack('<12i',raw))
        matched = sum(v == w for row, expected in zip(rows,reference[off:off+n]) for v,w in zip(row[:11],expected))
        if matched != n*11: raise RuntimeError('score mismatch at %d: %d/%d' % (off,matched,n*11))
        d['samples_completed'] += n
        d['matched_scores'] += matched
        d['batches'].append({'offset':off, 'count':n, 'matched_scores':matched, 'xsdb_wall_seconds':wall})
        d['wall_seconds_to_date'] = time.monotonic()-t0
        save()
    cycles = [row[11] & 0xffffffff for f in sorted(p.glob('batch_*.output.bin')) for row in struct.iter_unpack('<12i', f.read_bytes())]
    assert len(cycles) == 4400 and min(cycles)>0
    d.update(state='completed', ended_utc=now(), wall_seconds=time.monotonic()-t0,
             median_cpu_cycles=statistics.median(cycles), median_nominal_ms_650MHz=statistics.median(cycles)/650000,
             min_cpu_cycles=min(cycles), max_cpu_cycles=max(cycles))
    save()
except Exception as e:
    d.update(state='failed', ended_utc=now(), error=repr(e), traceback=traceback.format_exc())
    save()
    raise
