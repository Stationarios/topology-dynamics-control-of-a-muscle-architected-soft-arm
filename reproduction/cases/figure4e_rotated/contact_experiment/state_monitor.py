"""Stage-aware numerical tracing; retains versioned checkpoints and recent states."""
import json,pickle
from collections import deque
import numpy as np

class FirstNonfinite(RuntimeError):
    pass

class StateMonitor:
    full_scan_start = 2.5
    detailed_scan_start = 4.1
    suspects=[178,179,195,196,197,198,199]
    metric_fields={'velocity_collection','omega_collection','internal_forces','internal_torques','external_forces','external_torques','kappa','dilatation','internal_stress'}
    def __init__(self,env,output,smoke=False):
        self.env,self.output,self.smoke=env,output,smoke
        self.systems=env.rod_list+env.cylinder_list
        self.step=0;self.recent=deque(maxlen=50);self.scans=0;self.event=None
    def states(self,indices):
        return {i:{k:(v.copy() if isinstance(v,np.ndarray) else v) for k,v in self.systems[i].__dict__.items() if isinstance(v,(np.ndarray,int,float,bool,str))} for i in indices}
    def atomic(self,path,value):
        temp=path.with_suffix(path.suffix+'.tmp')
        with temp.open('wb') as f:pickle.dump(value,f,protocol=pickle.HIGHEST_PROTOCOL)
        temp.replace(path)
    def scan(self,stage,time,force=False):
        if not force and not self.smoke and time<self.full_scan_start:return
        full=force or self.smoke or self.step%100==0
        if not full and time<self.detailed_scan_start:return
        indices=range(len(self.systems)) if full else self.suspects
        bad=[];metrics={}
        for i in indices:
            for key,value in self.systems[i].__dict__.items():
                if not isinstance(value,np.ndarray) or not np.issubdtype(value.dtype,np.number) or not value.size:continue
                finite=np.isfinite(value)
                if not finite.all():bad.append(dict(system=i,field=key,count=int((~finite).sum()),indices=np.argwhere(~finite)[:6].tolist()))
                if key in self.metric_fields and full and finite.all():
                    peak=float(np.abs(value).max())
                    if key not in metrics or peak>metrics[key]['max_abs']:metrics[key]=dict(system=i,max_abs=peak)
        self.scans+=1
        if full:
            with (self.output/'stage_summary.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(step=self.step,time=float(time),stage=stage,metrics=metrics))+'\n')
        if bad:
            self.event=dict(step=self.step,time=float(time),stage=stage,scope='all systems' if full else 'suspect systems',fields=bad)
            (self.output/'first_nonfinite.json').write_text(json.dumps(self.event,indent=2))
            self.atomic(self.output/'first_nonfinite_state.pickle',dict(event=self.event,system_states=self.states(range(len(self.systems))),recent_states=list(self.recent)))
            raise FirstNonfinite(f'First observed nonfinite at {time:.9f} s, stage {stage}')
    def end_step(self,time):
        if self.smoke or time>=4.1:self.recent.append(dict(step=self.step,time=float(time),states=self.states(self.suspects)))
    def install(self):
        for i,block in enumerate(self.env.simulator._memory_blocks):
            original=block.update_internal_forces_and_torques
            def wrapped(time,original=original,i=i):
                result=original(time);self.scan(f'after_internal_block_{i}',time);return result
            block.update_internal_forces_and_torques=wrapped
        features=self.env.simulator._features
        for i,feature in enumerate(list(features)):
            name=feature.__qualname__
            def wrapped(sim,time,feature=feature,name=name):
                result=feature(sim,time);self.scan('after_'+name,time);return result
            features[i]=wrapped
        original=self.env.simulator.constrain_rates
        def rates(time):
            self.scan('after_dynamic_before_rate_constraints',time)
            result=original(time);self.scan('after_rate_constraints',time);return result
        self.env.simulator.constrain_rates=rates
        original_values=self.env.simulator.constrain_values
        def values(time):
            result=original_values(time);self.scan('after_kinematic_and_value_constraints',time);return result
        self.env.simulator.constrain_values=values
