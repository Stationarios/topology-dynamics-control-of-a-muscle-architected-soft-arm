"""Reconstruct matched-phase axial torque budgets from existing ring checkpoints."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'reproduction/runs/figure3a'
OUT=ROOT/'reproduction/reports/figure3a_angular_updates'
CONFIGS=[('dropout-diagnostic-01','step-0010000',1e-5),('dropout-diagnostic-01','step-0020000',1e-5),('dropout-diagnostic-01','step-0025000',1e-5),('dropout-gyro-midpoint-01','step-0010000',1e-5),('dropout-gyro-midpoint-01','step-0018000',1e-5),('dropout-gyro-midpoint-01','step-0090000',1e-5),('dropout-gyro-midpoint-01','step-0140000',1e-5),('dropout-halfstep-01','step-0019999',5e-6),('dropout-halfstep-01','step-0035999',5e-6)]

def audit(name,folder,dt):
    file=BASE/name/'checkpoints'/folder/'restart/rod_98.npz'
    with np.load(file,allow_pickle=True) as f:s={k:f[k] for k in f.files}
    w=s['omega_collection'];n=w.shape[1];I=np.eye(n);F=np.pad(I,((0,0),(1,1)),mode='wrap')
    for j in range(5):
        F[:,1:-1]=(-F[:,2:]-F[:,:-2]+2*F[:,1:-1])/4;F[:,0]=0;F[:,-1]=0
    A=(I-F[:,1:-1]).T
    filtered=not(name=='dropout-halfstep-01' and int(folder.split('-')[1])%2==1)
    pre=np.linalg.solve(A,w.T).T if filtered else w.copy()
    alpha=s['alpha_collection'];old=pre-dt*alpha
    if 'gyro-midpoint' in name:
        z=old[2];zm=(z+pre[2])/2;beta=(s['mass_second_moment_of_inertia'][2,2]-s['mass_second_moment_of_inertia'][0,0])*s['inv_mass_second_moment_of_inertia'][0,0]
        C=dt*beta*(z-zm/2);u=pre[0]-dt*alpha[0]+dt*beta*pre[1]*zm/2;v=pre[1]-dt*alpha[1]-dt*beta*pre[0]*zm/2
        old[0]=(u-C*v)/(1+C*C);old[1]=(C*u+v)/(1+C*C)
    D=np.empty_like(s['director_collection'])
    for k in range(n):
        axis=-dt/2*w[:,k];theta=np.linalg.norm(axis);a=axis/(theta+1e-14);x,y,z=a;C=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        R=np.eye(3)-np.sin(theta)*C+(1-np.cos(theta))*(C@C);D[:,:,k]=R@s['director_collection'][:,:,k]
    m=s['internal_couple'];ev=s['voronoi_dilatation'];kap=s['kappa'];weight=s['rest_voronoi_lengths']/ev**3
    scaled=m/ev**3;diff=scaled-np.roll(scaled,1,axis=1)
    cross=np.cross(kap.T,m.T).T*weight;quad=.5*(cross+np.roll(cross,1,axis=1))
    shear=np.cross(np.einsum('ijk,jk->ik',D,s['tangents']).T,s['internal_stress'].T).T*s['rest_lengths']
    jw=np.einsum('ijk,jk->ik',s['mass_second_moment_of_inertia'],old)/s['dilatation']
    gyro=np.cross(jw.T,old.T).T;unsteady=jw*s['dilatation_rate']/s['dilatation'];damp=-s['dissipation_constant_for_torques']*old*s['lengths']
    calc=diff+quad+shear+gyro+unsteady+damp
    reconstruction_error=float(np.max(abs(calc-s['internal_torques'])))
    assert reconstruction_error<1e-8
    external=np.einsum('ijk,jk->ik',s['mass_second_moment_of_inertia'],alpha)/s['dilatation']-s['internal_torques']
    factor=dt*s['dilatation']/s['mass_second_moment_of_inertia'][2,2]
    terms=dict(couple_difference=diff,curvature_cross_couple=quad,shear_stretch=shear,gyro=gyro,stretch_rate=unsteady,rayleigh=damp,external=external)
    budget={k:float(np.mean(v[2]*factor)) for k,v in terms.items()}
    budget['filter']=float(np.mean(w[2]-pre[2]));net=float(np.mean(w[2]-old[2]));residual=net-sum(budget.values());assert abs(residual)<1e-9
    k0=s['rest_kappa'];B=s['bend_matrix'];cosine=float(np.sum((kap[1]*B[0,0]*k0[0]-kap[0]*B[1,1]*k0[1])*weight));sine=-float(np.sum((kap[0]*B[0,0]*k0[0]+kap[1]*B[1,1]*k0[1])*weight));capacity=float(np.hypot(cosine,sine))
    drive=float(external[2].sum());damping=float(np.sum(s['dissipation_constant_for_torques']*s['lengths']));nodes=np.flatnonzero(abs(external[2])>1e-7)
    return dict(run=name,time=float(s['time']),checkpoint=str(file.relative_to(ROOT)),checkpoint_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),torque_reconstruction_max_abs_error=reconstruction_error,mean_axial_speed=float(w[2].mean()),mean_axial_increment=net,increment_budget=budget,budget_residual=float(residual),connection_elements=nodes.tolist(),external_axis3_torques=external[2,nodes].tolist(),total_external_axial_torque=drive,frozen_uniform_roll_elastic_capacity=capacity,drive_to_capacity=drive/capacity,total_rotational_damping_coefficient=damping,drive_over_damping_speed_estimate=drive/damping)

def main():
    rows=[audit(*c) for c in CONFIGS]
    OUT.mkdir(exist_ok=True)
    (OUT/'axial_origin.json').write_text(json.dumps(dict(records=rows,scope='Matched-phase reconstruction of existing checkpoints. Frozen-geometry uniform-roll capacity is a reduced local calculation, not the stability boundary of the full arm. No integration steps taken.'),indent=2),encoding='utf-8')
    print('Reconstructed',len(rows),'checkpoints. Maximum torque residual:',max(r['torque_reconstruction_max_abs_error'] for r in rows))

if __name__=='__main__':main()
