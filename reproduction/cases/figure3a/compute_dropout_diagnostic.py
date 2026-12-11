"""Continue the zero-wave checkpoint with phase tracing and versioned saves."""
import argparse
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'local_weakness'))
sys.path.insert(0, str(ROOT / 'reproduction/cases/figure4e_rotated/contact_experiment'))
import numpy as np
from compute_local_weakness import PARAMETERS
from wave_mask import install
from state_monitor import StateMonitor, FirstNonfinite


class Monitor(StateMonitor):
    full_scan_start = 3.5
    detailed_scan_start = 3.65
    suspects = list(range(62, 65)) + list(range(96, 101)) + list(range(180, 197))

    def __init__(self, env, output, smoke=False):
        self.env, self.output, self.smoke = env, output, smoke
        self.systems = env.rod_list
        self.step = 0
        self.recent = deque(maxlen=150)
        self.scans = 0
        self.event = None

    def scan(self, stage, time, force=False):
        # Reuse the established stage scanner with shifted tracing thresholds.
        if not (force or self.smoke or self.step % 100 == 0 or time >= 3.65):
            return
        if self.smoke or time >= 3.65:
            self.recent.append(dict(step=self.step, time=float(time), stage=stage,
                                    states=self.states([97, 98, 99])))
        super().scan(stage, time, force=force)

    def end_step(self, time):
        pass


def restore(env, directory):
    times = []
    for i, rod in enumerate(env.rod_list):
        with np.load(directory / f'rod_{i}.npz', allow_pickle=True) as data:
            for key, value in data.items():
                if key == 'time':
                    times.append(value.item())
                elif value.shape:
                    getattr(rod, key)[:] = value
                else:
                    setattr(rod, key, value)
    assert len(set(times)) == 1
    from elastica._elastica_numba._boundary_conditions import _ConstrainPeriodicBoundaries
    for index, constraint in env.simulator._constraints:
        if isinstance(constraint, _ConstrainPeriodicBoundaries):
            rod = env.simulator._systems[index]
            constraint.constrain_values(rod, times[0])
            constraint.constrain_rates(rod, times[0])
    checked = 0
    for i, rod in enumerate(env.rod_list):
        with np.load(directory / f'rod_{i}.npz', allow_pickle=True) as data:
            for key, value in data.items():
                if key != 'time' and np.issubdtype(value.dtype, np.number):
                    assert np.array_equal(getattr(rod, key), value), (i, key)
                    assert np.isfinite(value).all(), (i, key)
                    checked += 1
    return np.float64(times[0]), checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--smoke-steps', type=int, default=0)
    parser.add_argument('--half-step', action='store_true', help='Continue at 5e-6 s from 3.6 s; retain original filter cadence')
    parser.add_argument('--gyro-midpoint', action='store_true', help='Use midpoint gyroscopic kick from the original 3.6 s checkpoint')
    parser.add_argument('--geometry-reaction',action='store_true',help='Apply ring orientation reaction as a nodal force couple')
    parser.add_argument('--step-divisor',type=int,choices=[1,2,4,8],default=1,help='Refinement with the source filter count retained per physical time')
    parser.add_argument('--stop-time',type=float,default=3.81)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    restart = ROOT / 'reproduction/runs/figure3a/wave-dropout-01/checkpoints/checkpoint-step-0050000/restart'
    divisor=2 if args.half_step else args.step_divisor
    if args.half_step and args.step_divisor!=1:parser.error('Use either --half-step or --step-divisor')
    if args.half_step or args.gyro_midpoint or args.geometry_reaction or divisor!=1:
        restart = ROOT / 'reproduction/runs/figure3a/dropout-diagnostic-01/checkpoints/step-0010000/restart'
    if divisor!=1 and args.gyro_midpoint and not args.geometry_reaction:parser.error('Combined refinement and gyro midpoint is reserved for the geometry-reaction validation')
    metadata = dict(status='initializing', restart=str(restart), stop_time=args.stop_time,
                    runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    restart_policy='Restore arrays; synchronize periodic ghosts only; no extra rate filtering',
                    trace_policy='All rods every 100 steps; suspect rods every stage after 3.65 s; last 150 phase states of rings 97-99')
    metadata['parameters']=PARAMETERS
    metadata['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [ROOT/'Cases/Figure3a/Transport/set_environment.py',ROOT/'Cases/arm_function.py',
                  ROOT/'elastica/_elastica_numba/_rod/_muscular_rod.py',
                  ROOT/'elastica/_elastica_numba/_rod/_data_structures.py',
                  ROOT/'elastica/timestepper/symplectic_steppers.py']}
    metadata['restart_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in restart.glob('*.npz')}
    def write():
        (output / 'metadata.json').write_text(json.dumps(metadata, indent=2))
    write()
    started = time.perf_counter()
    os.chdir(ROOT / 'Cases/Figure3a/Transport')
    from Cases.Figure3a.Transport.set_environment import Environment
    env = Environment(2., **PARAMETERS)
    if divisor!=1:
        env.time_step = 1e-5/divisor
        env.total_steps = int(round(env.final_time / env.time_step / env.learning_step))
        env.step_skip = int(1. / (env.rendering_fps * env.time_step))
    env.reset()
    t, checked = restore(env, restart)
    env.clear_callback()
    metadata.update(restart_time=float(t), identical_numeric_fields=checked,
                    wave_mask=install(env, 0.), time_step=float(env.time_step))
    assert args.stop_time>t
    if args.gyro_midpoint:
        from angular_midpoint import install as install_midpoint
        metadata['angular_update']=install_midpoint(env)
        metadata['angular_update_sha256']=hashlib.sha256((Path(__file__).parent/'local_weakness/angular_midpoint.py').read_bytes()).hexdigest()
    if args.geometry_reaction:
        sys.path.insert(0,str(Path(__file__).parent/'connection_experiment'))
        from geometry_reaction import install as install_reaction
        metadata['connection_reaction']=install_reaction(env)
        metadata['connection_reaction_sha256']=hashlib.sha256((Path(__file__).parent/'connection_experiment/geometry_reaction.py').read_bytes()).hexdigest()
    monitor = Monitor(env, output, smoke=bool(args.smoke_steps))
    if args.gyro_midpoint:
        # Retain dense phase tracing around the known failure; scan sparsely later.
        original_scan=monitor.scan
        def window_scan(stage,time,force=False):
            if args.smoke_steps or force or time<=3.85 or monitor.step%1000==0:
                original_scan(stage,time,force=force)
        monitor.scan=window_scan
        metadata['trace_policy']='Dense original phase policy through 3.85 s; full-rod stage scans every 1000 steps thereafter'
    if divisor!=1:
        # Filters are discrete smoothing operators, not dt-scaled viscous terms.
        # Apply once per original 1e-5 s interval to preserve application count.
        filter_count = 0
        for _, constraint in env.simulator._constraints:
            if type(constraint).__name__ in ('DampingFilterBC', 'DampingFilterBCRingRod'):
                original = constraint.constrain_rates
                def matched_rates(system, time, original=original):
                    if monitor.step % divisor == 0:
                        return original(system, time)
                constraint.constrain_rates = matched_rates
                filter_count += 1
        metadata.update(filter_policy=f'Original order-5 filter once per {divisor} refined steps; original physical-time application count',step_divisor=divisor,
                        matched_filter_constraints=filter_count,
                        comparison='Time-step refinement with matched filter cadence; different within-interval splitting')
    monitor.install()
    (output / 'checkpoints').mkdir()
    milestones = deque(v for v in [3.6,3.64,3.7,3.75,3.78,3.8,3.85,4.,4.5,5.] if t<v<=args.stop_time)
    aligned_steps={v:int(np.ceil((v-float(t))/1e-5))*divisor for v in milestones}
    limit = args.smoke_steps or int(np.ceil((args.stop_time - t)/1e-5))*divisor
    metadata['checkpoint_alignment']='Milestones and stop use integer multiples of the original-step grid; refined checkpoints are after the same filter application'
    write()
    last_checkpoint=time.perf_counter()
    metadata['status'] = 'integrating'
    write()
    print('Restart verified:', checked, 'identical finite numerical fields; time', float(t), flush=True)
    try:
        for step in range(limit):
            monitor.step = step + 1
            t, _, done = env.step([], t)
            if done:
                monitor.scan('source_stop', t, force=True)
                raise RuntimeError('Source stop without monitored nonfinite')
            due=bool(milestones and step+1>=aligned_steps[milestones[0]])
            if due or step + 1 == limit or time.perf_counter()-last_checkpoint>=1800:
                monitor.scan('before_checkpoint',t,force=True)
                destination = output / 'checkpoints' / f'step-{step+1:07d}'
                destination.mkdir()
                env.save_state(str(destination / 'restart'), t, verbose=False)
                (destination / 'metadata.json').write_text(json.dumps(dict(time=float(t), valid_at_save=True)))
                if due:
                    milestones.popleft()
                last_checkpoint=time.perf_counter()
            if step % 100 == 0 and args.geometry_reaction:
                record=dict(time=float(t),step=step+1,rings={str(i):dict(mean_omega3=float(env.rod_list[i].omega_collection[2].mean()),max_omega=float(abs(env.rod_list[i].omega_collection).max()),max_transverse=float(np.linalg.norm(env.rod_list[i].omega_collection[:2],axis=0).max())) for i in [1,63,64,97,98,99]})
                with (output/'rotation_summary.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(record)+'\n')
            if step % 1000 == 0:
                metadata.update(reached_time=float(t), completed_steps=step+1,
                                elapsed_seconds=time.perf_counter()-started)
                write()
                print('Progress', step+1, float(t), flush=True)
        metadata['status'] = 'smoke_completed' if args.smoke_steps else 'completed'
    except FirstNonfinite:
        metadata.update(status='diagnostic_stop', first_nonfinite=monitor.event)
    except Exception as exc:
        metadata.update(status='failed', error=repr(exc))
        raise
    finally:
        monitor.atomic(output / 'observations.pickle', dict(histories=env.post_processing_dict_list,
                       pressure_histories=env.post_processing_list_for_pressure_force_dicts,
                       schema_version=1,rod_counts=dict(straight=len(env.straight_rod_list),ring=len(env.ring_rod_list_outer),helical=len(env.helical_rod_list)),
                       rendering_fps=env.rendering_fps))
        metadata.update(reached_time=float(t), completed_steps=monitor.step,
                        elapsed_seconds=time.perf_counter()-started)
        write()
    print('Finished:', metadata['status'], flush=True)


if __name__ == '__main__':
    main()
