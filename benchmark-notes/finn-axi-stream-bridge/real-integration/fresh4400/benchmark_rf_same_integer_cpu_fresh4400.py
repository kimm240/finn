from pathlib import Path
import ctypes, datetime, hashlib, json, os, platform, statistics, struct, time

r = Path(__file__).resolve().parent
out = r / 'same_integer_cpu_fresh4400_20261211'
out.mkdir(exist_ok=True)
inp = r / 'fresh4400_finn_integer_inputs.txt'
libpath = r / 'scalehls_integer8_full_probe_20261210/native.so'
board = r / 'zynq7_finn_fresh4400_20261211'
rows = [list(map(int, line.split())) for line in inp.read_text().splitlines()]
assert len(rows) == 4400 and all(len(row) == 256 and min(row) >= -128 and max(row) <= 127 for row in rows)
input_bytes = bytes(value % 256 for row in rows for value in row)
board_input_bytes = b''.join(path.read_bytes() for path in sorted(board.glob('batch_*.input.bin')))
assert input_bytes == board_input_bytes, 'CPU and board inputs differ'
actual_board = []
for path in sorted(board.glob('batch_*.output.bin')):
    data = path.read_bytes()
    assert len(data) % 60 == 0
    actual_board.extend(tuple(x[:11]) for x in struct.iter_unpack('<15i', data))
assert len(actual_board) == len(rows)
allowed = sorted(os.sched_getaffinity(0))
cpu = allowed[-1]
os.sched_setaffinity(0, {cpu})
lib = ctypes.CDLL(str(libpath))
fn = lib.rf_integer8
fn.argtypes = [ctypes.POINTER(ctypes.c_int8), ctypes.POINTER(ctypes.c_int32)]
fn.restype = None
inputs = [(ctypes.c_int8 * 256)(*row) for row in rows]
output = (ctypes.c_int32 * 11)()
for x in inputs[:20]:
    fn(x, output)
times = []
matched = 0
mismatches = []
start_wall = time.perf_counter()
for i, x in enumerate(inputs):
    t = time.perf_counter_ns()
    fn(x, output)
    times.append(time.perf_counter_ns() - t)
    for j, ref in enumerate(actual_board[i]):
        if output[j] == ref:
            matched += 1
        elif len(mismatches) < 10:
            mismatches.append([i, j, output[j], ref])
elapsed = time.perf_counter() - start_wall
st = sorted(times)
report = {
    'status': 'completed' if matched == 48400 else 'mismatch',
    'scope': 'x86 native C++ single-thread same quantized graph and 4400 inputs; timed ctypes call includes Python call overhead; excludes preprocessing and data transfer; shared host',
    'cpu': platform.processor(), 'machine': platform.machine(), 'pinned_cpu': cpu,
    'samples': len(rows), 'warmup_calls': 20, 'matched_board_scores': matched,
    'total_scores': 48400, 'first_mismatches': mismatches,
    'median_ms': statistics.median(times) / 1e6,
    'p95_nearest_rank_ms': st[(95 * len(st) + 99) // 100 - 1] / 1e6,
    'mean_ms': statistics.mean(times) / 1e6, 'measured_loop_wall_seconds': elapsed,
    'input_sha256': hashlib.sha256(inp.read_bytes()).hexdigest(),
    'board_input_bytes_sha256': hashlib.sha256(board_input_bytes).hexdigest(),
    'native_library_sha256': hashlib.sha256(libpath.read_bytes()).hexdigest(),
    'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'caveat': 'x86 host, not board ARM; compare FPGA numbers only with their different hardware, interfaces, and timing boundaries explicit.'
}
(out / 'per_call_ns.txt').write_text(''.join(str(t) + '\n' for t in times))
(out / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
if mismatches:
    raise SystemExit(1)
