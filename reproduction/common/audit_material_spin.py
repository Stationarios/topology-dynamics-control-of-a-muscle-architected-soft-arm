"""Audit material spin about actual centerline tangents on all saved rods."""
import argparse,json
from pathlib import Path
import numpy as np

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--state',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    rows=[]
    for path in args.state.glob('rod_*.npz'):
        with np.load(path,allow_pickle=True) as s:
            w=s['omega_collection'];D=s['director_collection'];p=s['position_collection']
            ring='ring_rod_flag' in s.files and bool(s['ring_rod_flag'])
            tangent=np.roll(p,-1,axis=1)-p if ring else np.diff(p,axis=1)
            lengths=np.linalg.norm(tangent,axis=0);assert np.all(lengths>0)
            tangent/=lengths;local_tangent=np.einsum('ijk,jk->ik',D,tangent)
            spin=np.sum(w*local_tangent,axis=0)
            assert np.isfinite(spin).all()
            rows.append(dict(rod=int(path.stem.split('_')[1]),ring=ring,time=float(s['time']),mean_tangent_spin=float(spin.mean()),rms_tangent_spin=float(np.sqrt(np.mean(spin**2))),mean_omega3=float(w[2].mean()),rms_total_angular_speed=float(np.sqrt(np.mean(np.sum(w*w,axis=0)))),max_angular_component=float(abs(w).max()),min_director_tangent_cosine=float(local_tangent[2].min()),cached_material_stretch_range=[float((s['sigma'][2]-s['rest_sigma'][2]+1).min()),float((s['sigma'][2]-s['rest_sigma'][2]+1).max())],max_shear_strain=float(np.linalg.norm(s['sigma'][:2]-s['rest_sigma'][:2],axis=0).max())))
    result=dict(state=str(args.state),rods=rows,global_min_director_tangent_cosine=min(r['min_director_tangent_cosine'] for r in rows),global_cached_material_stretch_range=[min(r['cached_material_stretch_range'][0] for r in rows),max(r['cached_material_stretch_range'][1] for r in rows)],global_max_shear_strain=max(r['max_shear_strain'] for r in rows),largest_abs_mean_tangent_spin=max(abs(r['mean_tangent_spin']) for r in rows),largest_rms_tangent_spin=max(r['rms_tangent_spin'] for r in rows),top_mean_spin=sorted(rows,key=lambda r:abs(r['mean_tangent_spin']),reverse=True)[:10],scope='Endpoint centerline tangents reconstructed from positions. Includes ring, straight and helical rods. Local spin is distinct from whole-arm rigid rotation or transverse bending motion.')
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['largest_abs_mean_tangent_spin','largest_rms_tangent_spin','top_mean_spin']},indent=2))
if __name__=='__main__':main()
