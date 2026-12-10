"""Run a local transverse-activation reduction with the original squid model."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import pickle
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('NUMBA_CACHE_DIR', str(ROOT / '.cache' / 'numba'))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'matplotlib'))

PARAMETERS = dict(
    COLLECT_DATA_FOR_POSTPROCESSING=True,
    k_straight_straight_connection_spring_scale=0.166,
    k_straight_straight_connection_contact_scale=2.0,
    k_ring_ring_spring_connection_scale=0.241,
    k_ring_straight_spring_connection_scale=1.0,
    k_ring_straight_spring_torque_connection_scale=5,
    k_ring_straight_contact_connection_scale=10.0,
    k_ring_helical_spring_connection_scale=1.0,
    k_ring_helical_contact_connection_scale=96,
)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New run directory')
    parser.add_argument('--region',choices=['normal','proximal','distal'],required=True)
    parser.add_argument('--smoke-steps',type=int,default=0)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    from importlib.util import spec_from_file_location,module_from_spec
    isolated=ROOT/'reproduction/cases/squid_tentacle/half_load'
    provenance=json.loads((isolated/'provenance.json').read_text())
    assert hashlib.sha256((ROOT/provenance['original']).read_bytes()).hexdigest()==provenance['original_sha256']
    assert hashlib.sha256((isolated/'env.py').read_bytes()).hexdigest()==provenance['copy_sha256']
    spec=spec_from_file_location('Cases.SquidTentacle._half_load',isolated/'env.py')
    module=module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    Environment=module.Environment
    sys.path.insert(0,str(isolated))
    from force_ledger import ForceLedger
    import numpy as np
    from tqdm import tqdm
    os.chdir(ROOT / 'Cases' / 'SquidTentacle')
    started = time.perf_counter()
    metadata = dict(schema_version=1, started_utc=datetime.now(timezone.utc).isoformat(),
                    python=sys.version, executable=sys.executable, final_time=0.08,
                    parameters=PARAMETERS, status='initializing',
                    versions={n:importlib.metadata.version(n) for n in
                              ['numpy','scipy','numba','matplotlib','tqdm']})
    metadata['source_sha256'] = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for folder in ['Cases', 'Connections', 'elastica']
        for p in (ROOT/folder).rglob('*') if p.suffix in ['.py', '.npz']}
    def write_metadata():
        temp = output / 'metadata.json.tmp'
        temp.write_text(json.dumps(metadata, indent=2), encoding='utf-8')
        temp.replace(output / 'metadata.json')
    write_metadata()
    try:
        env = Environment(0.08, **PARAMETERS)
        total_steps, _ = env.reset()
        rings=env.ring_rod_list_outer
        count=int(round(0.2*len(rings)))
        selected=[] if args.region=='normal' else (list(range(count)) if args.region=='proximal' else list(range(len(rings)-count,len(rings))))
        ring_indices={id(r):i for i,r in enumerate(rings)}
        activation_forcings={}
        for sys_idx,forcing in env.simulator._ext_forces_torques:
            system=env.simulator._systems[sys_idx]
            if type(forcing).__name__=='MuscleFiberForceActivationStepFunction':
                assert id(system) in ring_indices
                i=ring_indices[id(system)]
                assert i not in activation_forcings
                activation_forcings[i]=forcing
                assert forcing.activation_factor==1.0
                if i in selected:forcing.activation_factor=0.5
        assert len(activation_forcings)==len(rings)==96 and len(selected)==(0 if args.region=='normal' else 19)
        # Check the original activation law at its peak, then restore initial state.
        for i,r in enumerate(rings):
            initial=r.fiber_activation.copy()
            activation_forcings[i].apply_forces(r,0.038)
            assert np.allclose(r.fiber_activation,0.5 if i in selected else 1.0)
            r.fiber_activation[:]=initial
        metadata['experiment']=dict(region=args.region,activation_scale=1.0 if args.region=='normal' else 0.5,club_mass_g=0.9,source_club_mass_g=1.8,geometry_club_mass_g=1.8,stalk_mass_g=2.4,load_provenance=provenance,
            selected_ring_indices=selected,selected_count=len(selected),total_rings=len(rings),
            fraction=len(selected)/len(rings),definition='Equal-count proximal/distal stalk ring blocks; club excluded',
            activation_time_s=0.038,activation_exponent=15,source_files_modified=False)
        metadata['runner_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        ledger=ForceLedger(env,output,smoke=bool(args.smoke_steps));ledger.install()
        metadata['force_ledger_sha256']=hashlib.sha256((isolated/'force_ledger.py').read_bytes()).hexdigest()
        metadata['force_ledger_policy']=dict(window_s=[0.025,0.065],interval_s=0.001,scope='13 longitudinal rods',constraint_effect='nodal impulse, not a continuous force')
        checkpoint_dir=output/'checkpoints';checkpoint_dir.mkdir()
        checkpoint_times=[0.04,0.06]
        metadata.update(time_step=float(env.time_step), total_steps=int(total_steps),
                        initialization_seconds=time.perf_counter()-started, status='integrating')
        write_metadata()
        sim_start = time.perf_counter()
        t, done = np.float64(0), False
        limit=min(total_steps,args.smoke_steps) if args.smoke_steps else total_steps
        for step in tqdm(range(limit)):
            ledger.active=bool(args.smoke_steps or (0.025<=float(t)<=0.065 and step%800==0))
            ledger.record=None
            t, _, done = env.step([], t)
            ledger.finish(t)
            due=bool(checkpoint_times and t>=checkpoint_times[0])
            if due or done or step+1==limit:
                state=dict(time=float(t),step=step+1,
                    system_states=[{k:v for k,v in r.__dict__.items() if isinstance(v,(np.ndarray,int,float,bool,str))} for r in env.rod_list],
                    histories=env.post_processing_dict_list,
                    pressure_histories=env.post_processing_list_for_pressure_force_dicts,
                    club_length=env.club_length,rendering_fps=env.rendering_fps,
                    experiment=metadata['experiment'],valid_at_save=not done)
                checkpoint=checkpoint_dir/f"{'terminal' if done else 'checkpoint'}-step-{step+1:07d}.pickle"
                with checkpoint.with_suffix('.pickle.tmp').open('wb') as stream:pickle.dump(state,stream,protocol=pickle.HIGHEST_PROTOCOL)
                checkpoint.with_suffix('.pickle.tmp').replace(checkpoint)
                if due:checkpoint_times.pop(0)
                print('Checkpoint saved:',checkpoint.name,'time',float(t),flush=True)
            if done:
                break
        # Store only observations and plotting parameters, not a live simulator.
        payload = dict(schema_version=1, histories=env.post_processing_dict_list,
                       pressure_histories=env.post_processing_list_for_pressure_force_dicts,
                       club_length=env.club_length, rendering_fps=env.rendering_fps)
        temp = output / 'observations.pickle.tmp'
        with temp.open('wb') as stream:
            pickle.dump(payload, stream, protocol=pickle.HIGHEST_PROTOCOL)
        temp.replace(output / 'observations.pickle')
        finite = all(np.isfinite(np.asarray(h['position'])).all() and
                     np.isfinite(np.asarray(h['velocity'])).all()
                     for h in payload['histories'])
        metadata.update(force_ledger_records=ledger.count,status=('smoke_completed' if args.smoke_steps else 'completed') if not done and finite else 'invalid',
                        reached_time=float(t), completed_steps=step+1,
                        position_velocity_finite=bool(finite),
                        integration_seconds=time.perf_counter()-sim_start,
                        total_seconds=time.perf_counter()-started)
        write_metadata()
        print('Saved observations:', output, flush=True)
        if metadata['status'] not in ['completed','smoke_completed']:
            raise RuntimeError('Invalid simulation; observations retained for diagnosis')
    except Exception as exc:
        metadata.update(error=repr(exc))
        if metadata['status'] in ['initializing', 'integrating']:
            metadata['status'] = 'failed'
        write_metadata()
        raise

if __name__ == '__main__':
    main()
