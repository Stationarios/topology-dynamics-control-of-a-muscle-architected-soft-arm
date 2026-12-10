"""Check the changed kick against its equation and the reduced exact dynamics."""
from pathlib import Path
import sys
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(Path(__file__).parent/'local_weakness'))
from angular_midpoint import angular_kick


def main():
    rng = np.random.default_rng(14)
    n,dt = 30,1e-5
    J = np.zeros((3,3,n));inv=J.copy()
    for i,r in enumerate([1.,1.,2.]):
        J[i,i]=r;inv[i,i]=1/r
    w=rng.normal(size=(3,n))*1000
    b=rng.normal(size=(3,n))*200
    gyro=np.cross((np.einsum('ijk,jk->ik',J,w)).T,w.T).T
    gyro=np.einsum('ijk,jk->ik',inv,gyro)
    alpha=b+gyro
    new=w.copy();angular_kick(new,alpha,J,inv,dt)
    mid=(new+w)/2
    gm=np.einsum('ijk,jk->ik',inv,np.cross(np.einsum('ijk,jk->ik',J,mid).T,mid.T).T)
    residual=float(np.max(abs(new-w-dt*(b+gm))))
    assert residual<1e-11
    pure=w.copy();angular_kick(pure,gyro,J,inv,dt)
    E=lambda a:.5*np.sum(a*np.einsum('ijk,jk->ik',J,a),axis=0)
    drift=float(np.max(abs(E(pure)/E(w)-1)))
    assert drift<1e-12
    assert np.array_equal(pure[2],w[2])
    output=ROOT/'reproduction/reports/figure3a_local_weakness/angular_midpoint_validation.json'
    output.write_text(json.dumps(dict(midpoint_equation_max_abs_residual=residual,
                                     isolated_gyro_energy_max_relative_drift=drift,
                                     axis3_unchanged=True),indent=2))
    print(output.read_text())


if __name__=='__main__':main()
