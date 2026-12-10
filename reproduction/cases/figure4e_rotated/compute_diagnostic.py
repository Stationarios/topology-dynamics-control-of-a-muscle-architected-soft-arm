"""Run an isolated revised-contact rotated-cross comparison at the source time step."""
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
    parser.add_argument('--smoke-steps', type=int, default=0)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    import Cases.Figure4e.GraspRotatedCross.set_environment as model
    sys.path.insert(0,str(ROOT/'reproduction/cases/figure4e_rotated/contact_experiment'))
    import contact_revised
    from state_monitor import StateMonitor
    import numpy as np
    experiment = ROOT/'reproduction/cases/figure4e_rotated/contact_experiment'
    provenance = json.loads((experiment/'provenance.json').read_text())
    assert hashlib.sha256((ROOT/provenance['original']).read_bytes()).hexdigest() == provenance['original_sha256']
    assert hashlib.sha256((experiment/'contact_revised.py').read_bytes()).hexdigest() == provenance['revised_sha256']
    capture = dict(active=False, rods=[], cylinders=[], time=0.0, count=0)
    class InstrumentedContact(contact_revised.ExternalContactForMemoryBlock):
        def apply_forces(self, rod_one, index_one, cylinder_two, index_two):
            if not capture['active']:
                return super().apply_forces(rod_one,index_one,cylinder_two,index_two)
            before = [r.external_forces.copy() for r in capture['rods']]
            super().apply_forces(rod_one,index_one,cylinder_two,index_two)
            record = dict(time=capture['time'], phase='midstep contact group', rods=[], cylinders=[])
            for idx,r,f in zip([195,196],capture['rods'],before):
                record['rods'].append(dict(index=idx, position=r.position_collection.copy(),
                    velocity=r.velocity_collection.copy(), lengths=r.lengths.copy(),
                    tangents=r.tangents.copy(), radius=r.radius.copy(), kappa=r.kappa.copy(),
                    dilatation=r.dilatation.copy(), contact_force=r.external_forces.copy()-f))
            for c in capture['cylinders']:
                record['cylinders'].append(dict(position=c.position_collection.copy(),
                    directors=c.director_collection.copy(),length=np.asarray(c.length).copy(),
                    radius=np.asarray(c.radius).copy(),velocity=c.velocity_collection.copy()))
            # Append independent records so a later interruption retains earlier samples.
            with (output/'local_diagnostics.pickle-stream').open('ab') as stream:
                pickle.dump(record,stream,protocol=pickle.HIGHEST_PROTOCOL)
                stream.flush()
            capture['count'] += 1
    model.ExternalContactForMemoryBlock = InstrumentedContact
    Environment = model.Environment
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
        metadata['adjustment'] = 'Revised contact only; original source time step and physical parameters'
        metadata['contact_provenance'] = provenance
        metadata['runner_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        metadata['diagnostics'] = dict(start_time_s=3.8, interval_s=0.002, rods=[195,196],
            contact_force='actual aggregate node-force increment across the contact group',
            phase='midstep contact evaluation; not per-object normal-force decomposition')
        metadata['checkpoint_interval_wall_seconds'] = 1800
        metadata['monitor_sha256'] = hashlib.sha256((experiment/'state_monitor.py').read_bytes()).hexdigest()
        total_steps, _ = env.reset()
        monitor = StateMonitor(env,output,smoke=bool(args.smoke_steps))
        monitor.install()
        milestones = [2.5,3.8,4.1]
        checkpoint_dir = output/'checkpoints'
        checkpoint_dir.mkdir()
        metadata['monitor_policy'] = dict(full_scan_start_s=2.5,full_scan_stride_steps=100,suspect_every_step_start_s=4.1,suspects=monitor.suspects,recent_state_steps=50,checkpoint_milestones=milestones)
        capture['rods'] = [env.rod_list[i] for i in [195,196]]
        capture['cylinders'] = env.cylinder_list
        assert len(env.helical_rod_list)==8 and env.time_step==1e-5
        metadata.update(time_step=float(env.time_step), total_steps=int(total_steps),
                        initialization_seconds=time.perf_counter()-started, status='integrating')
        write_metadata()
        sim_start = time.perf_counter()
        t, done = np.float64(0), False
        last_checkpoint = time.perf_counter()
        diagnostic_stride = max(1, round(0.002/env.time_step))
        limit = min(total_steps,args.smoke_steps) if args.smoke_steps else total_steps
        for step in tqdm(range(limit)):
            capture['active'] = bool(args.smoke_steps or (step*env.time_step >= 3.8 and step % diagnostic_stride == 0))
            capture['time'] = float(t + env.time_step/2)
            monitor.step = step+1
            t, _, done = env.step([], t)
            monitor.end_step(t)
            milestone_due = bool(milestones and t >= milestones[0])
            if time.perf_counter()-last_checkpoint >= 1800 or done or milestone_due or args.smoke_steps:
                monitor.scan('before_checkpoint',t,force=True)
                checkpoint = dict(time=float(t), step=step+1, histories=env.post_processing_dict_list, pressure_histories=env.post_processing_list_for_pressure_force_dicts, rod_counts=dict(straight=len(env.straight_rod_list),ring=len(env.ring_rod_list_outer),helical=len(env.helical_rod_list)), rendering_fps=env.rendering_fps, system_states=[{k:v for k,v in system.__dict__.items() if isinstance(v,(np.ndarray,int,float,bool,str))} for system in env.rod_list+getattr(env, 'cylinder_list', [])])
                checkpoint_path = checkpoint_dir/f"{'terminal' if done else 'checkpoint'}-step-{step+1:07d}.pickle"
                checkpoint['valid_at_save'] = not done
                checkpoint['monitor_policy'] = metadata['monitor_policy']
                with checkpoint_path.with_suffix('.pickle.tmp').open('wb') as checkpoint_file:
                    pickle.dump(checkpoint, checkpoint_file, protocol=pickle.HIGHEST_PROTOCOL)
                checkpoint_path.with_suffix('.pickle.tmp').replace(checkpoint_path)
                if milestone_due:milestones.pop(0)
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
        metadata.update(status=('smoke_completed' if args.smoke_steps else 'completed') if not done and finite else 'invalid',
                        local_diagnostic_records=capture['count'],
                        reached_time=float(t), completed_steps=step+1,
                        position_velocity_finite=bool(finite),
                        integration_seconds=time.perf_counter()-sim_start,
                        total_seconds=time.perf_counter()-started)
        write_metadata()
        print('Saved observations:', output, flush=True)
        if metadata['status'] not in ['completed','smoke_completed']:
            raise RuntimeError('Invalid simulation; observations retained for diagnosis')
    except Exception as exc:
        metadata.update(error=repr(exc), local_diagnostic_records=capture['count'])
        if 'monitor' in locals():
            metadata['first_nonfinite'] = monitor.event
            metadata['completed_steps'] = monitor.step
            metadata['reached_time'] = monitor.event['time'] if monitor.event else float(t)
            metadata['monitor_scans'] = monitor.scans
            metadata['total_seconds'] = time.perf_counter()-started
            # Save accumulated callbacks even when a stage check stops inside a step.
            monitor.atomic(output/'observations.pickle',dict(schema_version=1,histories=env.post_processing_dict_list,pressure_histories=env.post_processing_list_for_pressure_force_dicts,rod_counts=dict(straight=len(env.straight_rod_list),ring=len(env.ring_rod_list_outer),helical=len(env.helical_rod_list)),rendering_fps=env.rendering_fps))
            if monitor.event:metadata['status']='diagnostic_stop' 
        if metadata['status'] in ['initializing', 'integrating']:
            metadata['status'] = 'failed'
        write_metadata()
        raise

if __name__ == '__main__':
    main()





