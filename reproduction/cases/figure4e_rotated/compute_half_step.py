"""Run the Figure4e.GraspRotatedCross model and save observations before any plotting."""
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
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    from Cases.Figure4e.GraspRotatedCross.set_environment import Environment
    import numpy as np
    from tqdm import tqdm
    os.chdir(ROOT / 'Cases' / 'Figure4e' / 'GraspRotatedCross')
    started = time.perf_counter()
    metadata = dict(schema_version=1, started_utc=datetime.now(timezone.utc).isoformat(),
                    python=sys.version, executable=sys.executable, final_time=5.0,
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
        env = Environment(5.0, **PARAMETERS)
        env.time_step = 5.0e-6
        env.total_steps = int(round(env.final_time / env.time_step / env.learning_step))
        env.step_skip = int(1.0 / (env.rendering_fps * env.time_step))
        metadata['adjustment'] = 'Half time step: 5e-6 s; original source time step 1e-5 s'
        metadata['checkpoint_interval_wall_seconds'] = 1800
        total_steps, _ = env.reset()
        metadata.update(time_step=float(env.time_step), total_steps=int(total_steps),
                        initialization_seconds=time.perf_counter()-started, status='integrating')
        write_metadata()
        sim_start = time.perf_counter()
        t, done = np.float64(0), False
        last_checkpoint = time.perf_counter()
        for step in tqdm(range(total_steps)):
            t, _, done = env.step([], t)
            if time.perf_counter()-last_checkpoint >= 1800 or done:
                checkpoint = dict(time=float(t), step=step+1, histories=env.post_processing_dict_list, pressure_histories=env.post_processing_list_for_pressure_force_dicts, rod_counts=dict(straight=len(env.straight_rod_list),ring=len(env.ring_rod_list_outer),helical=len(env.helical_rod_list)), rendering_fps=env.rendering_fps, system_states=[{k:v for k,v in system.__dict__.items() if isinstance(v,(np.ndarray,int,float,bool,str))} for system in env.rod_list+getattr(env, 'cylinder_list', [])])
                with (output/'checkpoint.pickle.tmp').open('wb') as checkpoint_file:
                    pickle.dump(checkpoint, checkpoint_file, protocol=pickle.HIGHEST_PROTOCOL)
                (output/'checkpoint.pickle.tmp').replace(output/'checkpoint.pickle')
                print('Checkpoint saved at',float(t),flush=True)
                last_checkpoint=time.perf_counter()
            if done:
                break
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
        metadata.update(status='completed' if not done and finite else 'invalid',
                        reached_time=float(t), completed_steps=step+1,
                        position_velocity_finite=bool(finite),
                        integration_seconds=time.perf_counter()-sim_start,
                        total_seconds=time.perf_counter()-started)
        write_metadata()
        print('Saved observations:', output, flush=True)
        if metadata['status'] != 'completed':
            raise RuntimeError('Invalid simulation; observations retained for diagnosis')
    except Exception as exc:
        metadata.update(error=repr(exc))
        if metadata['status'] in ['initializing', 'integrating']:
            metadata['status'] = 'failed'
        write_metadata()
        raise

if __name__ == '__main__':
    main()





