"""Run the Figure2c model and save observations before any plotting."""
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
    parser.add_argument('--scale',type=float,choices=[0.,.5,1.],required=True)
    parser.add_argument('--smoke-steps',type=int,default=0)
    parser.add_argument('--restart', type=Path)
    parser.add_argument('--output', type=Path, required=True, help='New run directory')
    args = parser.parse_args()
    args.stage="Transport"
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    from importlib import import_module
    Environment = import_module('Cases.Figure3a.'+args.stage+'.set_environment').Environment
    import numpy as np
    from tqdm import tqdm
    sys.path.insert(0,str(ROOT/'reproduction/cases/figure3a/local_weakness'))
    from wave_mask import install
    restart = args.restart.resolve() if args.restart else None
    os.chdir(ROOT / 'Cases' / 'Figure3a' / args.stage)
    started = time.perf_counter()
    metadata = dict(schema_version=1, started_utc=datetime.now(timezone.utc).isoformat(),
                    python=sys.version, executable=sys.executable, final_time=3.0 if args.stage == 'Inject' else 2.0,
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
        env = Environment(metadata['final_time'], **PARAMETERS)
        total_steps, _ = env.reset()
        metadata.update(time_step=float(env.time_step), total_steps=int(total_steps),
                        initialization_seconds=time.perf_counter()-started, status='integrating')
        write_metadata()
        sim_start = time.perf_counter()
        t, done = np.float64(0), False
        if args.stage == 'Transport':
            if restart is None:
                raise ValueError('--restart is required for Transport')
            t = env.load_state(str(restart), verbose=True)
            metadata['restart_time'] = float(t)
        metadata['wave_mask']=install(env,args.scale)
        metadata['experiment']=dict(scale=args.scale,material_band=[.35,.55],definition='Scale only traveling LM/TM values actually written; preserve original threshold/overwrite semantics and all other forcings')
        metadata['runner_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        metadata['wave_mask_sha256']=hashlib.sha256((ROOT/'reproduction/cases/figure3a/local_weakness/wave_mask.py').read_bytes()).hexdigest()
        metadata['restart_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in restart.glob('*.npz')}
        baseline=json.loads((ROOT/'reproduction/runs/figure3a/baseline-01/transport/metadata.json').read_text())
        relevant=[p for p in baseline['source_sha256'] if p.startswith(('Cases\\Figure3a','Cases\\arm_function','Connections','elastica'))]
        assert all(metadata['source_sha256'][p]==baseline['source_sha256'][p] for p in relevant)
        metadata['baseline_source_hashes_matched']=len(relevant)
        write_metadata()
        checkpoint_dir=output/'checkpoints';checkpoint_dir.mkdir()
        milestones=[3.5,4.,4.5]
        last_checkpoint=time.perf_counter()
        limit=min(total_steps,args.smoke_steps) if args.smoke_steps else total_steps
        for step in tqdm(range(limit)):
            t, _, done = env.step([], t)
            due=bool(milestones and t>=milestones[0])
            if due or done or time.perf_counter()-last_checkpoint>=1800 or step+1==limit:
                destination=checkpoint_dir/f"{'terminal' if done else 'checkpoint'}-step-{step+1:07d}"
                destination.mkdir()
                valid=not done and all(np.isfinite(v).all() for r in env.rod_list for v in r.__dict__.values() if isinstance(v,np.ndarray) and np.issubdtype(v.dtype,np.number))
                env.save_state(str(destination/'restart'),t,verbose=True)
                part=dict(schema_version=1,histories=env.post_processing_dict_list,pressure_histories=env.post_processing_list_for_pressure_force_dicts,rod_counts=dict(straight=len(env.straight_rod_list),ring=len(env.ring_rod_list_outer),helical=len(env.helical_rod_list)),rendering_fps=env.rendering_fps)
                with (destination/'observations.pickle.tmp').open('wb') as f:pickle.dump(part,f,protocol=pickle.HIGHEST_PROTOCOL)
                (destination/'observations.pickle.tmp').replace(destination/'observations.pickle')
                (destination/'metadata.json').write_text(json.dumps(dict(time=float(t),step=step+1,valid_at_save=valid,scale=args.scale),indent=2))
                if due:milestones.pop(0)
                last_checkpoint=time.perf_counter()
                print('Checkpoint retained:',destination,'time',float(t),flush=True)
            if done:
                break
        env.save_state(str(output / 'restart'), t, verbose=True)
        # Store only observations and plotting parameters, not a live simulator.
        payload = dict(schema_version=1, histories=env.post_processing_dict_list,
                       pressure_histories=env.post_processing_list_for_pressure_force_dicts,
                       rod_counts=dict(straight=len(env.straight_rod_list), ring=len(env.ring_rod_list_outer), helical=len(env.helical_rod_list)), rendering_fps=env.rendering_fps)
        temp = output / 'observations.pickle.tmp'
        with temp.open('wb') as stream:
            pickle.dump(payload, stream, protocol=pickle.HIGHEST_PROTOCOL)
        temp.replace(output / 'observations.pickle')
        finite = all(np.isfinite(np.asarray(h['position'])).all() and
                     np.isfinite(np.asarray(h['velocity'])).all()
                     for h in payload['histories'])
        metadata.update(status=('smoke_completed' if args.smoke_steps else 'completed') if not done and finite else 'invalid',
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


