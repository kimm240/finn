from pathlib import Path
import csv,json,datetime
p=Path(__file__).resolve().parent;rows=[];ignored=0;errors=[]
for f in sorted(p.glob("*.json")):
 try:d=json.loads(f.read_text())
 except (ValueError,OSError) as e:errors.append({"file":f.name,"error":type(e).__name__});continue
 if not isinstance(d,dict) or d.get("schema_version")!=1 or not all(k in d for k in ("run_id","stage","scope")):
  ignored+=1;continue
 rows.append({"run_id":d["run_id"],"stage":d["stage"],"state":d.get("state"),"start_utc":d.get("start_utc"),"end_utc":d.get("end_utc"),"wall_seconds":d.get("wall_seconds"),"child_user_cpu_seconds":d.get("child_user_cpu_seconds"),"child_system_cpu_seconds":d.get("child_system_cpu_seconds"),"exit_code":d.get("exit_code"),"record":f.name})
rows.sort(key=lambda x:(x["start_utc"] or "",x["record"]))
keys=("run_id","stage","state","start_utc","end_utc","wall_seconds","child_user_cpu_seconds","child_system_cpu_seconds","exit_code","record")
with (p/"stage_timing_catalog.csv").open("w",newline="") as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
r={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"timed_stage.py schema version 1 records found in this timing directory only; individual command intervals, not independent agent development time or end-to-end build durations", "number_of_stage_records":len(rows),"states":{s:sum(x["state"]==s for x in rows) for s in sorted(set(x["state"] or "unknown" for x in rows))},"ignored_non_stage_json":ignored,"unreadable_or_invalid_json":errors,"limitations":["Does not include stage timers stored outside this directory or runs without a compatible record", "Some runs are concurrent, paused, retried, cached, failed, or ran with different workloads; read original records and logs before comparing or summing", "No independent specification-to-verified-implementation agent time is inferred", "wall and child CPU seconds have distinct meanings; descendant CPU can exceed wall with parallel work", "No claims about FPGA latency or accuracy follow from command duration"],"records":rows}
(p/"stage_timing_catalog.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps({k:v for k,v in r.items() if k not in ("records","limitations")},indent=2))
