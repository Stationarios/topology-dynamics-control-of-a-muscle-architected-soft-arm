"""Launch two independent weakness runs and plot when both have completed."""
import os,sys,subprocess,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3]
os.chdir(ROOT)
rep=ROOT/'reproduction';jobs=[]
LOGDIR=rep/'logs'/'squid_tentacle';LOGDIR.mkdir(parents=True,exist_ok=True)
state=dict(started_utc=datetime.now(timezone.utc).isoformat(),status='running',jobs=[])
def save():
 p=LOGDIR/'squid-half-load-batch.json';tmp=p.with_suffix('.json.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(p)
for region in ['normal','proximal','distal']:
 output=rep/'runs/squid_tentacle'/f'half-load-{region}-01'
 if output.exists():raise FileExistsError(output)
for region in ['normal','proximal','distal']:
 logbase=LOGDIR/f'squid-half-load-{region}-01';stdout=open(str(logbase)+'.stdout.log','w');stderr=open(str(logbase)+'.stderr.log','w')
 process=subprocess.Popen([sys.executable,str(rep/'cases/squid_tentacle/compute_half_load.py'),'--region',region,'--output',str(rep/'runs/squid_tentacle'/f'half-load-{region}-01')],stdout=stdout,stderr=stderr)
 job=dict(region=region,pid=process.pid,status='running');state['jobs'].append(job);jobs.append((process,job,stdout,stderr));save();print('Started',region,'PID',process.pid,flush=True)
for process,job,stdout,stderr in jobs:
 job['exit_code']=process.wait();stdout.close();stderr.close();job['status']='completed' if job['exit_code']==0 else 'failed';save();print(job,flush=True)
if any(job['exit_code'] for _,job,_,_ in jobs):state['status']='failed';save();raise SystemExit('At least one run failed; successful outputs retained')
try:
 for region in ['normal','proximal','distal']:
  subprocess.run([sys.executable,str(rep/'cases/squid_tentacle/plot.py'),'--run',str(rep/'runs/squid_tentacle'/f'half-load-{region}-01')],check=True)
 subprocess.run([sys.executable,str(rep/'cases/squid_tentacle/compare_half_load.py')],check=True)
except Exception as exc:state.update(status='postprocessing_failed',error=repr(exc));save();raise
state.update(status='completed',finished_utc=datetime.now(timezone.utc).isoformat());save()
print('Three half-load simulations and comparison completed.',flush=True)
