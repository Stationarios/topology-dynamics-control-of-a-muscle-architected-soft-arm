"""Verify early stop and checkpoint preservation in a disposable short run."""
import sys,runpy,json,pickle
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'reproduction/cases/figure4e_rotated/contact_experiment'))
from state_monitor import StateMonitor,FirstNonfinite
original=StateMonitor.scan
injected=False
def scan(self,stage,time,**kwargs):
 global injected
 if self.smoke and self.step==2 and stage=='after_internal_block_0' and not injected:
  self.systems[195].velocity_collection[0,-1]=np.nan
  injected=True
 return original(self,stage,time,**kwargs)
StateMonitor.scan=scan
out=ROOT/'reproduction/runs/figure4e_rotated/diagnostic-fault-smoke-02'
sys.argv=['compute_diagnostic.py','--output',str(out),'--smoke-steps','3']
try:runpy.run_path(str(ROOT/'reproduction/cases/figure4e_rotated/compute_diagnostic.py'),run_name='__main__')
except FirstNonfinite:pass
else:raise AssertionError('Injected anomaly did not stop integration')
m=json.loads((out/'metadata.json').read_text());assert m['status']=='diagnostic_stop'
e=json.loads((out/'first_nonfinite.json').read_text());assert e['step']==2 and e['stage']=='after_internal_block_0'
assert any(f['system']==195 and f['field']=='velocity_collection' for f in e['fields'])
files=list((out/'checkpoints').glob('*.pickle'));assert len(files)==1
with files[0].open('rb') as f:cp=pickle.load(f)
assert cp['valid_at_save'] and cp['step']==1
with (out/'first_nonfinite_state.pickle').open('rb') as f:failure=pickle.load(f)
assert len(failure['recent_states'])==1
assert np.isfinite(cp['system_states'][195]['velocity_collection']).all()
assert not np.isfinite(failure['system_states'][195]['velocity_collection']).all()
assert (out/'observations.pickle').is_file()
normal=ROOT/'reproduction/runs/figure4e_rotated/diagnostic-smoke-01'
assert len(list((normal/'checkpoints').glob('*.pickle')))==3
(normal/'validation.json').write_text(json.dumps(dict(versioned_checkpoint_count=3,fault_injection='passed',fault_stage=e['stage'],previous_checkpoint_preserved=True,observations_saved=True),indent=2))
print('Stage-stop, failed-state capture, valid checkpoint preservation and observations save passed.')
