"""Check source-law agreement, force/moment balance, and virtual work."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT))
from geometry_reaction import source_global_torques,nodal_reaction,apply_reaction
from Connections.connect_ring_straight_rods import OrthogonalRodsSideBySideJoint as SourceJoint

def main():
    rng=np.random.default_rng(41)
    errors=[];deformation_work_errors=[];rng_deformation=np.random.default_rng(42)
    for _ in range(30):
        points=np.array([[1.,0.,-1.,0.],[0.,1.,0.,-1.],[0.,0.,0.,0.]])+rng.normal(size=(3,4))*.1
        torque=rng.normal(size=3)*10;F=nodal_reaction(points,torque);r=points-points.mean(axis=1,keepdims=True)
        force_err=float(np.max(abs(F.sum(axis=1))));moment=np.cross(r.T,F.T).sum(axis=0)
        moment_err=float(np.max(abs(moment-torque)))
        translation=rng.normal(size=3);omega=rng.normal(size=3);v=translation[:,None]+np.cross(omega,r.T).T
        power_err=float(abs(np.sum(F*v)-np.dot(torque,omega)))
        assert max(force_err,moment_err,power_err)<1e-11
        errors.append([force_err,moment_err,power_err])
        # The force couple is dual to the least-squares geometric angular rate,
        # also for arbitrary deforming reference-node velocities.
        velocity=rng_deformation.normal(size=(3,4));M=np.eye(3)*np.sum(r*r)-r@r.T
        geometric_rate=np.linalg.solve(M,np.cross(r.T,velocity.T).sum(axis=0))
        work_error=float(abs(np.sum(F*velocity)-np.dot(torque,geometric_rate)))
        assert work_error<1e-11
        deformation_work_errors.append(work_error)
    # Source law uses the same exact formula; compare both applied material torques.
    p1=rng.normal(size=(3,8));p2=rng.normal(size=(3,8));idx1=np.array([0,2,4]);idx2=np.array([1,3,5]);n=3
    hinge=rng.normal(size=(3,n));hinge/=np.linalg.norm(hinge,axis=0);perp=rng.normal(size=(3,n));direction=rng.normal(size=(3,n));radius=np.ones(8)*.1;lengths=np.ones(8);kt=np.array([1.,2.,3.]);angles=np.array([0.,.2,-.4]);D=np.repeat(np.eye(3)[:,:,None],8,axis=2)
    t1=np.zeros((3,8));t2=np.zeros((3,8))
    SourceJoint._apply_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction,D,D,t1,t2)
    tau=source_global_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction)
    law_error=float(np.max(abs(t1[:,idx1]-tau)));assert law_error<1e-12
    assert np.max(abs(t2[:,idx2]+tau))<1e-12
    first=np.zeros((3,8));forces=np.zeros((3,8))
    apply_reaction(tau,idx1,idx2,(idx2+1)%8,(idx2+2)%8,(idx2+3)%8,p2,D,first,forces)
    assert np.max(abs(first-t1))<1e-12
    assert np.max(abs(forces.sum(axis=1)))<1e-12
    assert np.max(abs(np.cross(p2.T,forces.T).sum(axis=0)+tau.sum(axis=1)))<1e-11
    # Check nontrivial material frames and rigid changes of global coordinates.
    Dr=np.empty_like(D)
    for j in range(8):
        Q,_=np.linalg.qr(rng.normal(size=(3,3)))
        if np.linalg.det(Q)<0:Q[:,0]*=-1
        Dr[:,:,j]=Q
    old_one=np.zeros((3,8));old_two=np.zeros((3,8));new_one=np.zeros((3,8));new_forces=np.zeros((3,8))
    SourceJoint._apply_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction,Dr,Dr,old_one,old_two)
    apply_reaction(tau,idx1,idx2,(idx2+1)%8,(idx2+2)%8,(idx2+3)%8,p2,Dr,new_one,new_forces)
    frame_error=float(np.max(abs(old_one-new_one)));assert frame_error<1e-11
    Q,_=np.linalg.qr(rng.normal(size=(3,3)))
    if np.linalg.det(Q)<0:Q[:,0]*=-1
    points=p2[:,:4];T=rng.normal(size=3);F=nodal_reaction(points,T)
    covariance_error=float(np.max(abs(nodal_reaction(Q@points,Q@T)-Q@F)));assert covariance_error<1e-11
    try:
        nodal_reaction(np.zeros((3,4)),np.ones(3))
    except ValueError:degenerate_rejected=True
    else:raise AssertionError('Degenerate geometry accepted')
    # A synthetic pure material roll at fixed centerline has no nodal velocity.
    original_roll_power=float(np.sum(t2[:,idx2]*np.array([[0.],[0.],[10.]])))
    new_roll_power=0.
    phases=np.linspace(0,2*np.pi,65);axial_torque=[]
    for phi in phases:
        roll=np.array([[np.cos(phi),np.sin(phi),0.],[-np.sin(phi),np.cos(phi),0.],[0.,0.,1.]])
        rolled=np.einsum('ij,jkn->ikn',roll,D);one=np.zeros((3,8));two=np.zeros((3,8))
        SourceJoint._apply_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction,D,rolled,one,two)
        axial_torque.append(float(two[2].sum()))
    cycle_work=float(np.trapz(axial_torque,phases))
    assert abs(cycle_work)>1e-6
    assert np.ptp(axial_torque)<1e-12
    assert abs(original_roll_power)>1e-6
    output=ROOT/'reproduction/reports/figure3a_connection_reaction';output.mkdir(exist_ok=True)
    result=dict(max_force_moment_rigid_work_errors=np.max(errors,axis=0).tolist(),source_torque_law_max_abs_error=law_error,deforming_cloud_virtual_work_max_error=max(deformation_work_errors),material_frame_torque_error=frame_error,rigid_coordinate_covariance_error=covariance_error,degenerate_geometry_rejected=degenerate_rejected,source_example_material_roll_power=original_roll_power,new_material_roll_power=new_roll_power,source_closed_material_roll_cycle_work=cycle_work,new_closed_material_roll_cycle_work=0.,scope='Algebraic and kinematic checks, not a complete coupled dynamics validation')
    (output/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
