"""Scale only values written by the original traveling-wave forcing."""
from types import SimpleNamespace
import numpy as np

class ScaledWave:
 def __init__(self,source,mask,scale):
  self.source=source;self.mask=np.asarray(mask,dtype=bool);self.scale=scale
  self.proxy=SimpleNamespace(fiber_activation=np.empty(self.mask.shape,dtype=float))
 def apply_forces(self,system,time=0.):
  # NaN is used only in an isolated scratch array, never in a simulator state.
  values=self.proxy.fiber_activation;values.fill(np.nan)
  self.source.apply_forces(self.proxy,time)
  written=np.isfinite(values)
  values[self.mask & written]*=self.scale
  system.fiber_activation[written]=values[written]
 def apply_torques(self,system,time=0.):return self.source.apply_torques(system,time)

def install(env,scale):
 n=env.straight_rod_list[0].n_elems
 lm_mask=((np.arange(n)+.5)/n>=.35)&((np.arange(n)+.5)/n<.55)
 ring_ids={id(r):i for i,r in enumerate(env.ring_rod_list_outer)}
 counts={'longitudinal_wave_forcings':0,'transverse_wave_forcings':0,'longitudinal_elements':np.flatnonzero(lm_mask).tolist(),'transverse_rings':[]}
 for i,(sysidx,forcing) in enumerate(list(env.simulator._ext_forces_torques)):
  system=env.simulator._systems[sysidx];name=type(forcing).__name__
  if name=='SigmoidActivationLongitudinalMuscles':
   mask=lm_mask;counts['longitudinal_wave_forcings']+=1
  elif name=='SigmoidActivationTransverseMuscles' and id(system) in ring_ids and lm_mask[ring_ids[id(system)]]:
   mask=np.ones_like(system.fiber_activation,dtype=bool);counts['transverse_wave_forcings']+=1;counts['transverse_rings'].append(ring_ids[id(system)])
  else:continue
  # Validate source overwrite/threshold semantics, including unchanged background.
  for t in [3.,3.1,3.2,3.5,3.7,4.,4.5,5.]:
   initial=np.linspace(.003,.02,len(mask));plain=SimpleNamespace(fiber_activation=initial.copy());forcing.apply_forces(plain,t)
   scratch=SimpleNamespace(fiber_activation=np.full(len(mask),np.nan));forcing.apply_forces(scratch,t);written=np.isfinite(scratch.fiber_activation)
   check=SimpleNamespace(fiber_activation=initial.copy());ScaledWave(forcing,mask,1.).apply_forces(check,t);assert np.array_equal(plain.fiber_activation,check.fiber_activation)
   expected=plain.fiber_activation.copy();expected[mask & written]*=scale
   check=SimpleNamespace(fiber_activation=initial.copy());ScaledWave(forcing,mask,scale).apply_forces(check,t);assert np.array_equal(check.fiber_activation,expected)
  env.simulator._ext_forces_torques[i]=(sysidx,ScaledWave(forcing,mask,scale))
 assert counts['longitudinal_wave_forcings']==8 and counts['transverse_wave_forcings']==36
 assert counts['longitudinal_elements']==counts['transverse_rings']==list(range(63,99))
 return counts
