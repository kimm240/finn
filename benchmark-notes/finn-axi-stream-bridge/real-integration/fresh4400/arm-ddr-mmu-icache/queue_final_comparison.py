from pathlib import Path
import datetime,hashlib,json,os,statistics,struct,time,traceback
p=Path(__file__).resolve().parent;rf=p.parent;out=p/"comparison_final.json"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
def alive():
 try:
  q=Path("/proc/856909");return q.joinpath("stat").read_text().split()[2]!="Z" and b"queue_after_ddr_nocache.py" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
save({"state":"waiting","scope":"same 4400 RF inputs, physical DDR MMU I-cache ARM vs prior CPU and FPGA runs"})
while True:
 d=json.loads((p/"queue_status.json").read_text())
 if d.get("state")=="completed":break
 if d.get("state") in ("failed","not_started"):save({"state":"not_started","reason":"DDR MMU I-cache job did not complete","queue":d});raise SystemExit(1)
 if not alive():save({"state":"not_started","reason":"DDR MMU I-cache queue process absent without terminal status"});raise SystemExit(1)
 time.sleep(30)
try:
 run=json.loads((p/"result.json").read_text());assert run["state"]=="completed" and run["samples_completed"]==4400 and run["matched_scores"]==48400
 def data(folder,kind):return b"".join(f.read_bytes() for f in sorted(folder.glob("batch_*."+kind+".bin")))
 inp=data(p,"input");assert len(inp)==4400*256 and hashlib.sha256(inp).hexdigest()==run["board_input_sha256"]
 rows=list(struct.iter_unpack("<15i",data(p,"output")));assert len(rows)==4400 and all(min(x[12:15])>0 for x in rows)
 def stats(v):
  v=sorted(v);return {"min_cycles":v[0],"median_cycles":statistics.median(v),"p95_nearest_rank_cycles":v[(95*len(v)+99)//100-1],"max_cycles":v[-1],"median_nominal_ms_650mhz":statistics.median(v)/650000}
 result={"state":"completed","generated_utc":now(),"scope":"same quantized RF model and 4400 inputs, physical DDR MMU I-cache ARM vs prior CPU and FPGA", "samples":4400,"input_sha256":hashlib.sha256(inp).hexdigest(),"caveats":["ARM I-cache and MMU enabled, D-cache disabled; bare-metal DDR code/stack and OCM buffers, not optimized Linux", "CPU phase sum direct OCM copies/model; FPGA includes CPU AXI copy/poll/read; ARM no-cache is model-only", "nominal 650 MHz and PMU not independently calibrated", "separate runs, differing design interfaces, memory placement, reset and cache warming; JTAG and pre/post processing excluded"],"results":{"ARM_DDR_MMU_icache":{"phase_order":["input_copy","model","output_copy"],"phase_timing":[stats([x[i] for x in rows]) for i in (12,13,14)],"sum_of_per_frame_phases":stats([sum(x[12:15]) for x in rows])}}}
 for name,folder,fmt in (("ARM_DDR_nocache","arm_cpu_ddr_nocache_fresh4400_20261211","<15i"),("ARM_DDR_cached","arm_cpu_dcache_fresh4400_20261211","<15i"),("ARM_icache","arm_cpu_icache_fresh4400_20261211","<15i"),("ARM_no_cache","arm_cpu_fresh4400_20261211","<12i"),("FINN","zynq7_finn_fresh4400_20261211","<15i"),("direct_HLS","zynq7_hls_fresh4400_20261211","<15i"),("direct_RTL","zynq7_rtl_fresh4400_20261211","<15i")):
  target=rf/folder;assert data(target,"input")==inp
  other=list(struct.iter_unpack(fmt,data(target,"output")));assert len(other)==4400
  match=sum(x==y for a,b in zip(rows,other) for x,y in zip(a[:11],b[:11]));assert match==48400,(name,match)
  cycles=[x[11]&0xffffffff for x in other] if name=="ARM_no_cache" else [sum(x[12:15]) for x in other]
  scope="model only" if name=="ARM_no_cache" else ("direct OCM copy, model, copy" if name in ("ARM_icache","ARM_DDR_cached","ARM_DDR_nocache") else "AXI input, poll, output")
  result["results"][name]={"matched_scores_vs_ddr_mmu_icache_arm":match,"timing":stats(cycles),"timing_scope":scope}
 save(result)
except Exception as e:save({"state":"failed","error":repr(e),"traceback":traceback.format_exc()});raise
