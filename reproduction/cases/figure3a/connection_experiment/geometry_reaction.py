"""Route the geometric ring reaction into a zero-resultant nodal force couple."""
import numpy as np
from numba import njit
from Connections.connect_ring_straight_rods import OrthogonalRodsSideBySideJoint as SourceJoint
from Connections.connect_ring_straight_rods import _get_rotation_matrix_for_1D_scale
from elastica._elastica_numba._linalg import _batch_dot,_batch_cross,_batch_matvec

@njit(cache=True)
def source_global_torques(kt,angles,index_one,index_two,hinge,perpendicular,pos_one,pos_two,radius_one,radius_two,lengths_one,connection_vec):
    link=pos_one[:,index_one+1]-pos_one[:,index_one]
    force=-_batch_dot(link,hinge)*hinge
    np.round_(force,12,force)
    torque_hinge=kt*_batch_cross(link/2,force)
    target_direction=_batch_matvec(_get_rotation_matrix_for_1D_scale(angles,hinge),perpendicular)
    target=pos_two[:,index_two]+connection_vec*(radius_one[index_one]+radius_two[index_two])+.5*lengths_one[index_one]*target_direction
    error=target-pos_one[:,index_one+1]
    np.round_(error,12,error)
    return torque_hinge+kt*_batch_cross(link/2,error)

@njit(cache=True)
def nodal_reaction(points,torque):
    # Minimum-norm forces F_j = a x r_j with sum(r_j)=0 and M a=torque.
    center=np.zeros(3)
    for j in range(4):center+=points[:,j]/4
    r=np.empty((3,4));M=np.zeros((3,3))
    for j in range(4):
        r[:,j]=points[:,j]-center
        squared=np.dot(r[:,j],r[:,j])
        for a in range(3):
            for b in range(3):M[a,b]+=(squared if a==b else 0.)-r[a,j]*r[b,j]
    c0=np.cross(M[1],M[2]);c1=np.cross(M[2],M[0]);c2=np.cross(M[0],M[1]);det=np.dot(M[0],c0)
    scale=np.trace(M)
    if scale<=0 or det<=1e-12*scale**3:
        raise ValueError('Degenerate ring reaction geometry')
    a=(torque[0]*c0+torque[1]*c1+torque[2]*c2)/det
    forces=np.empty((3,4))
    for j in range(4):forces[:,j]=np.cross(a,r[:,j])
    return forces

@njit(cache=True)
def apply_reaction(torques,index_one,index_two,opposite,hinge_side,hinge_opposite,pos_two,directors_one,torques_one,forces_two):
    for k in range(len(index_one)):
        for a in range(3):
            for b in range(3):torques_one[a,index_one[k]]+=directors_one[a,b,index_one[k]]*torques[b,k]
        indices=(index_two[k],opposite[k],hinge_side[k],hinge_opposite[k])
        points=np.empty((3,4))
        for j in range(4):points[:,j]=pos_two[:,indices[j]]
        forces=nodal_reaction(points,-torques[:,k])
        for j in range(4):
            for a in range(3):forces_two[a,indices[j]]+=forces[a,j]

class GeometryReactionJoint(SourceJoint):
    def apply_torques(self,rod_one,index_one,rod_two,index_two):
        tau=source_global_torques(self.kt,self.angle_btw_straight_ring_rods,index_one,index_two,
            self.hinge_direction_vector,self.perpendicular_direction_vector,
            rod_one.position_collection,rod_two.position_collection,rod_one.radius,rod_two.radius,
            rod_one.lengths,self.rod_spring_connection_vec)
        apply_reaction(tau,index_one,index_two,self.index_two_opposite_side,self.index_two_hing_side,
            self.index_two_hinge_opposite_side,rod_two.position_collection,rod_one.director_collection,
            rod_one.external_torques,rod_two.external_forces)

def install(env):
    groups=0;connections=0
    for *_,joint in env.simulator._connections:
        if type(joint) is SourceJoint:
            joint.__class__=GeometryReactionJoint;groups+=1;connections+=len(joint.kt)
    assert groups>0
    return dict(model='Geometric reaction force couple',connection_groups=groups,connections=connections,
        preserved='Source straight-rod torque, source torque law and stiffness, source spring/contact/pressure forces',
        changed='Ring reaction is a zero-resultant nodal force couple on connection/opposite/hinge/hinge-opposite nodes; no direct ring material torque',
        scope='Balances force and moment and rigid-ring virtual work. Not a proof that the entire source connection is derived from a conservative potential.')
