"""Dispatch the two transport-only local weakness runs and process their outputs."""
import sys,os,subprocess,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3];os.chdir(ROOT);rep=ROOT/'reproduction'
config=[(.5,'wave-weak50-01'),(0.,'wave-dropout-01')];jobs=[]
LOGDIR=rep/'logs'/'figure3a';LOGDIR.mkdir(parents=True,exist_ok=True)
state=dict(started_utc=datetime.now(timezone.utc).isoformat(),status='running',jobs=[])
def save():
 p=LOGDIR/'figure3a-local-weakness-batch.json';tmp=p.with_suffix('.json.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(p)
for scale,name in config:
 if (rep/'runs/figure3a'/name).exists():raise FileExistsError(name)
for scale,name in config:
 out=open(LOGDIR/f'figure3a-{name}.stdout.log','w');err=open(LOGDIR/f'figure3a-{name}.stderr.log','w')
 proc=subprocess.Popen([sys.executable,str(rep/'cases/figure3a/compute_local_weakness.py'),'--scale',str(scale),'--restart',str(rep/'runs/figure3a/baseline-01/inject/restart'),'--output',str(rep/'runs/figure3a'/name)],stdout=out,stderr=err)
 item=dict(scale=scale,run=name,pid=proc.pid,status='running');state['jobs'].append(item);jobs.append((proc,item,out,err));save();print('Started',item,flush=True)
for proc,item,out,err in jobs:
 item['exit_code']=proc.wait();item['status']='completed' if item['exit_code']==0 else 'failed';out.close();err.close();save();print(item,flush=True)
if any(item['exit_code'] for _,item,_,_ in jobs):state['status']='failed';save();raise SystemExit('A simulation failed; all saved outputs retained')
try:
 for _,name in config:
  for script in ['export_centerline','plot_surfaces']:
   subprocess.run([sys.executable,str(rep/f'common/{script}.py'),'--run',str(rep/'runs/figure3a'/name)],check=True)
 subprocess.run([sys.executable,str(rep/'cases/figure3a/compare_local_weakness.py')],check=True)
except Exception as exc:state.update(status='postprocessing_failed',error=repr(exc));save();raise
state.update(status='completed',finished_utc=datetime.now(timezone.utc).isoformat());save();print('Both simulations and comparison completed.',flush=True)
