from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;rf=p.parent;root=rf.parent;out=p/"queue_status.json";prior=rf/"arm_cpu_ddr_nocache_fresh4400_20261211/queue_status.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
def alive():
 try:
  q=Path("/proc/855587");return q.joinpath("stat").read_text().split()[2]!="Z" and b"queue_after_dcache.py" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
while True:
 d=json.loads(prior.read_text())
 if d.get("state")=="completed":break
 if d.get("state") in ("failed","not_started"):save({"state":"not_started","reason":"prior board run did not complete","prior":d});raise SystemExit(1)
 if not alive():save({"state":"not_started","reason":"prior board queue missing without terminal status"});raise SystemExit(1)
 progress=rf/"arm_cpu_ddr_nocache_fresh4400_20261211/result.json";n=json.loads(progress.read_text()).get("samples_completed") if progress.exists() else 0
 save({"state":"waiting_prior_board_run","prior_samples_completed":n});time.sleep(20)
r=json.loads((rf/"arm_cpu_ddr_nocache_fresh4400_20261211/result.json").read_text());assert r["state"]=="completed" and r["samples_completed"]==4400 and r["matched_scores"]==48400
save({"state":"running","scope":"physical ARM instruction cache and MMU enabled, data cache off, DDR code/stack, same RF inputs; prior JTAG run complete"})
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","rf-arm-ddr-mmu-icache-4400","--stage","board-run","--record",str(root/"timing/rf_arm_ddr_mmu_icache_4400_20261211.json"),"--log",str(root/"timing/rf_arm_ddr_mmu_icache_4400_20261211.log"),"--cwd",str(p),"--","nice","-n","10","python3",str(p/"run_all.py")]
rc=subprocess.run(cmd,stdin=subprocess.DEVNULL).returncode;save({"state":"completed" if rc==0 else "failed","exit_code":rc});raise SystemExit(rc)
