from pathlib import Path
import datetime,hashlib,json,os,statistics,struct,subprocess,time,traceback
p=Path(__file__).resolve().parent;rf=p.parent;board=rf/"zynq7_rf_axi_rtl_20261210";prior=rf/"zynq7_finn_fresh4400_20261211";runner=board/"cpu_cached";status=p/"result.json"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save():
 q=status.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,status)
d={"state":"running","started_utc":now(),"samples_target":4400,"samples_completed":0,"matched_scores":0,"batches":[],"scope":"physical Zynq Cortex-A9, same 4400 RF inputs and quantized model; separate measured input copy, model, output copy; instruction cache and MMU enabled, data cache disabled; code and stack in DDR", "caveats":["bare-metal instruction cache and MMU enabled, data cache disabled; code and stack in DDR; not an optimized Linux baseline", "configured 650 MHz and PMU not independently calibrated", "FPGA AXI path includes polling; CPU phase sum measures direct OCM copy, model and output copy; boundaries differ", "JTAG, preprocessing, postprocessing excluded", "board reset per 128-frame batch; instruction cache warms within each batch"]};save()
try:
 inputs=b"".join(f.read_bytes() for f in sorted(prior.glob("batch_*.input.bin")))
 ref=[x[:11] for f in sorted(prior.glob("batch_*.output.bin")) for x in struct.iter_unpack("<15i",f.read_bytes())]
 assert len(inputs)==4400*256 and len(ref)==4400
 d["board_input_sha256"]=hashlib.sha256(inputs).hexdigest();d["runner_sha256"]=hashlib.sha256((p/"runner.elf").read_bytes()).hexdigest();save();start=time.monotonic()
 for off in range(0,4400,128):
  n=min(128,4400-off);stem="batch_%04d_%03d"%(off,n);inp=p/(stem+".input.bin");out=p/(stem+".output.bin");log=p/(stem+".log");assert not out.exists() and not log.exists();inp.write_bytes(inputs[off*256:(off+n)*256])
  cmd=["/tools/Xilinx/Vitis/2024.2/bin/xsdb",str(board/"run_board.tcl"),str(board/"vivado/rf_board.runs/impl_1/system_wrapper.bit"),str(board/"vivado/rf_board.gen/sources_1/bd/system/ip/system_ps_0/ps7_init.tcl"),str(p/"runner.elf"),str(inp),str(out),str(n)]
  t=time.monotonic()
  with log.open("w") as f:proc=subprocess.run(cmd,cwd=p,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,timeout=60)
  wall=time.monotonic()-t;text=log.read_text(errors="replace")
  if proc.returncode or ("BOARD_TRANSFER_OK %d"%n) not in text:raise RuntimeError("board failed offset %d exit %d"%(off,proc.returncode))
  assert "RUNNER_CONTROL_REGISTERS 147132537 1091121153" in text,"unexpected cache/control registers"
  raw=out.read_bytes();assert len(raw)==n*60;rows=list(struct.iter_unpack("<15i",raw));matched=sum(v==w for row,e in zip(rows,ref[off:off+n]) for v,w in zip(row[:11],e));assert matched==n*11,(off,matched)
  d["samples_completed"]+=n;d["matched_scores"]+=matched;d["batches"].append({"offset":off,"count":n,"matched_scores":matched,"xsdb_wall_seconds":wall});d["wall_seconds_to_date"]=time.monotonic()-start;save()
 phases=[row[12:15] for f in sorted(p.glob("batch_*.output.bin")) for row in struct.iter_unpack("<15i",f.read_bytes())];assert len(phases)==4400 and all(min(x)>0 for x in phases)
 total=[sum(x) for x in phases];d.update(state="completed",ended_utc=now(),wall_seconds=time.monotonic()-start,median_phase_cycles=[statistics.median(x[i] for x in phases) for i in range(3)],median_total_cycles=statistics.median(total),median_total_nominal_ms_650mhz=statistics.median(total)/650000);save()
except Exception as e:d.update(state="failed",ended_utc=now(),error=repr(e),traceback=traceback.format_exc());save();raise
