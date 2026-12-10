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
    errors=[]
    for _ in range(30):
        points=np.array([[1.,0.,-1.,0.],[0.,1.,0.,-1.],[0.,0.,0.,0.]])+rng.normal(size=(3,4))*.1
        torque=rng.normal(size=3)*10;F=nodal_reaction(points,torque);r=points-points.mean(axis=1,keepdims=True)
        force_err=float(np.max(abs(F.sum(axis=1))));moment=np.cross(r.T,F.T).sum(axis=0)
        moment_err=float(np.max(abs(moment-torque)))
        translation=rng.normal(size=3);omega=rng.normal(size=3);v=translation[:,None]+np.cross(omega,r.T).T
        power_err=float(abs(np.sum(F*v)-np.dot(torque,omega)))
        assert max(force_err,moment_err,power_err)<1e-11
        errors.append([force_err,moment_err,power_err])
    # Source law uses the same exact formula; compare both applied material torques.
    p1=rng.normal(size=(3,8));p2=rng.normal(size=(3,8));idx1=np.array([0,2,4]);idx2=np.array([1,3,5]);n=3
    hinge=rng.normal(size=(3,n));hinge/=np.linalg.norm(hinge,axis=0);perp=rng.normal(size=(3,n));direction=rng.normal(size=(3,n));radius=np.ones(8)*.1;lengths=np.ones(8);kt=np.array([1.,2.,3.]);angles=np.array([0.,.2,-.4]);D=np.repeat(np.eye(3)[:,:,None],8,axis=2)
    t1=np.zeros((3,8));t2=np.zeros((3,8))
    SourceJoint._apply_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction,D,D,t1,t2)
    tau=source_global_torques(kt,angles,idx1,idx2,hinge,perp,p1,p2,radius,radius,lengths,direction)
    law_error=float(np.max(abs(t1[:,idx1]-tau)));assert law_error<1e-12
    assert np.max(abs(t2[:,idx2]+tau))<1e-12
    # A synthetic pure material roll at fixed centerline has no nodal velocity.
    original_roll_power=float(np.sum(t2[:,idx2]*np.array([[0.],[0.],[10.]])))
    new_roll_power=0.
    assert abs(original_roll_power)>1e-6
    output=ROOT/'reproduction/reports/figure3a_connection_reaction';output.mkdir(exist_ok=True)
    result=dict(max_force_moment_rigid_work_errors=np.max(errors,axis=0).tolist(),source_torque_law_max_abs_error=law_error,source_example_material_roll_power=original_roll_power,new_material_roll_power=new_roll_power,scope='Algebraic and kinematic checks, not a complete coupled dynamics validation')
    (output/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
