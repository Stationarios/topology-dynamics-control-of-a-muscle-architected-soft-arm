"""Sample force terms and rate-constraint impulses without changing dynamics."""
import pickle
import numpy as np
class ForceLedger:
 def __init__(self,env,output,smoke=False):
  self.env,self.output,self.smoke=env,output,smoke;self.rods=env.straight_rod_list;self.active=False;self.record=None;self.count=0
 def values(self,key):return [getattr(r,key).copy() for r in self.rods]
 def install(self):
  for i,feature in enumerate(list(self.env.simulator._features)):
   name=feature.__qualname__
   def wrapped(sim,time,feature=feature,name=name):
    if not self.active:return feature(sim,time)
    if self.record is None:
     self.record=dict(time_mid=float(time),position=self.values('position_collection'),velocity=self.values('velocity_collection'),internal_forces=self.values('internal_forces'),internal_torques=self.values('internal_torques'),feature_force_increments={},feature_torque_increments={})
    before=self.values('external_forces');before_torque=self.values('external_torques')
    result=feature(sim,time)
    self.record['feature_force_increments'][name]=[r.external_forces.copy()-a for r,a in zip(self.rods,before)]
    self.record['feature_torque_increments'][name]=[r.external_torques.copy()-a for r,a in zip(self.rods,before_torque)]
    return result
   self.env.simulator._features[i]=wrapped
  original=self.env.simulator.constrain_rates
  def rates(time):
   if not self.active:return original(time)
   before=self.values('velocity_collection');omega=self.values('omega_collection')
   result=original(time)
   self.record['velocity_before_constraints']=before
   self.record['constraint_nodal_impulse']=[r.mass[None,:]*(r.velocity_collection-v) for r,v in zip(self.rods,before)]
   self.record['constraint_angular_velocity_change']=[r.omega_collection-w for r,w in zip(self.rods,omega)]
   return result
  self.env.simulator.constrain_rates=rates
 def finish(self,time):
  if self.record is None:return
  self.record['time_end']=float(time);self.record['final_velocity']=self.values('velocity_collection')
  with (self.output/'force_ledger.pickle-stream').open('ab') as f:pickle.dump(self.record,f,protocol=pickle.HIGHEST_PROTOCOL)
  self.count+=1
