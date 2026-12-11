"""Dispatch five activation profiles with bounded concurrency and automatic analysis."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3];os.chdir(ROOT)
PROFILES=['proximal75','distal75','uniform75','favor_proximal','favor_distal']
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');a=parser.parse_args()
 logs=ROOT/'reproduction/logs/squid_tentacle';logs.mkdir(exist_ok=True)
 tag='activation-profiles-smoke' if a.smoke else 'activation-profiles-batch'
 state=dict(status='running',started_utc=datetime.now(timezone.utc).isoformat(),max_parallel=2,jobs=[])
 statepath=logs/(tag+'.json')
 def save():
  tmp=statepath.with_suffix('.json.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(statepath)
 active=[];pending=list(PROFILES)
 def start(profile):
  name=('activation-smoke-' if a.smoke else 'activation-')+profile+'-01'
  output=ROOT/'reproduction/runs/squid_tentacle'/name
  if output.exists():raise FileExistsError(output)
  out=(logs/(name+'.stdout.log')).open('w');err=(logs/(name+'.stderr.log')).open('w')
  cmd=[sys.executable,str(Path(__file__).with_name('compute_activation_profiles.py')),'--profile',profile,'--output',str(output)]
  if a.smoke:cmd+=['--smoke-steps','3']
  proc=subprocess.Popen(cmd,stdout=out,stderr=err)
  job=dict(profile=profile,run=name,pid=proc.pid,status='running');state['jobs'].append(job)
  active.append((proc,job,out,err));save();print('Started',profile,'PID',proc.pid,flush=True)
 while pending or active:
  while pending and len(active)<2:start(pending.pop(0))
  for item in active[:]:
   proc,job,out,err=item;code=proc.poll()
   if code is not None:
    job.update(exit_code=code,status='completed' if code==0 else 'failed');out.close();err.close();active.remove(item);save();print(job,flush=True)
  if active:time.sleep(3)
 if any(j['exit_code'] for j in state['jobs']):state['status']='failed';save();raise SystemExit(1)
 if not a.smoke:
  state['status']='postprocessing';save()
  try:subprocess.run([sys.executable,str(Path(__file__).with_name('compare_activation_profiles.py'))],check=True)
  except Exception as e:state.update(status='postprocessing_failed',error=repr(e));save();raise
 state.update(status='completed',finished_utc=datetime.now(timezone.utc).isoformat());save();print('Batch completed',flush=True)
if __name__=='__main__':main()
