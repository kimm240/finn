from pathlib import Path
import os,time,subprocess,json,datetime
base=Path('/home/user/ai-toolchain-benchmark-20261208')
record=base/'timing/vgg10_public_iq3_queue.json'
def save(state,**kw):
 d={'state':state,'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'public IQ-like 3-class stitched VGG10 RTL; not dataset accuracy',**kw}
 tmp=record.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,record)
def prior_live():
 try:
  p=Path('/proc/71141'); return p.joinpath('stat').read_text().split()[2]!='Z' and b'timed_stage.py' in p.joinpath('cmdline').read_bytes()
 except FileNotFoundError:return False
save('waiting_previous_vgg_rtlsim',previous_pid=71141)
while prior_live():time.sleep(15)
save('starting_timed_rtlsim')
os.execvp('python3',['python3','timing/timed_stage.py','--run-id','vgg10-public-iq3','--stage','stitched-rtl','--record','timing/vgg10_public_iq3_rtlsim.json','--log','timing/vgg10_public_iq3_rtlsim.log','--','bash','radioml_vgg10/env_vgg_synthetic3_20261211.sh','radioml_vgg10/verify_vgg_public_iq3_20261211.py'])
