"""Inventory numerical terminal-state anomalies without rerunning dynamics."""
import pickle,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
run=ROOT/'reproduction/runs/figure4e_rotated/revised-contact-01'
with (run/'checkpoint.pickle').open('rb') as f:d=pickle.load(f)
rows=[]
for i,state in enumerate(d['system_states']):
 for key,value in state.items():
  if not isinstance(value,np.ndarray) or not np.issubdtype(value.dtype,np.number):continue
  finite=np.isfinite(value);bad=~finite
  if value.size:
   good=value[finite]
   rows.append(dict(system=i,field=key,shape=list(value.shape),count=value.size,nonfinite=int(bad.sum()),nan=int(np.isnan(value).sum()),inf=int(np.isinf(value).sum()),finite_min=float(good.min()) if good.size else None,finite_max=float(good.max()) if good.size else None,max_abs_finite=float(np.abs(good).max()) if good.size else None,first_bad_indices=np.argwhere(bad)[:5].tolist()))
bad=[r for r in rows if r['nonfinite']]
out=run/'diagnostics';out.mkdir(exist_ok=True)
report=dict(time=d['time'],step=d['step'],systems=len(d['system_states']),numeric_fields=len(rows),nonfinite_fields=len(bad),affected_systems=sorted({r['system'] for r in bad}),fields=rows)
(out/'terminal_state_audit.json').write_text(json.dumps(report,indent=2))
print({k:v for k,v in report.items() if k!='fields'})
for i in report['affected_systems']:
 print('SYSTEM',i,[(r['field'],r['nonfinite'],r['count']) for r in bad if r['system']==i])
print('Distinct fields:',sorted({r['field'] for r in rows}))
