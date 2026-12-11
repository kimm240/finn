from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;rf=p.parent;root=rf.parent;out=p/"queue_status.json";prior=rf/"arm_cpu_icache_fresh4400_20261211/result.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
def alive():
 try:
  q=Path("/proc/847837");return q.joinpath("stat").read_text().split()[2]!="Z" and b"rf-arm-icache-4400" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
while True:
 d=json.loads(prior.read_text())
 if d.get("state")=="completed":break
 if d.get("state")=="failed":save({"state":"not_started","reason":"prior board run failed","error":d.get("error")});raise SystemExit(1)
 if not alive():save({"state":"not_started","reason":"prior board process missing without terminal status"});raise SystemExit(1)
 save({"state":"waiting_prior_board_run","prior_samples_completed":d.get("samples_completed")});time.sleep(20)
assert d["samples_completed"]==4400 and d["matched_scores"]==48400
save({"state":"running","scope":"physical ARM instruction/data cache and MMU enabled, same RF inputs; prior JTAG run complete"})
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","rf-arm-dcache-4400","--stage","board-run","--record",str(root/"timing/rf_arm_dcache_4400_20261211.json"),"--log",str(root/"timing/rf_arm_dcache_4400_20261211.log"),"--cwd",str(p),"--","nice","-n","10","python3",str(p/"run_all.py")]
rc=subprocess.run(cmd,stdin=subprocess.DEVNULL).returncode
save({"state":"completed" if rc==0 else "failed","exit_code":rc});raise SystemExit(rc)
