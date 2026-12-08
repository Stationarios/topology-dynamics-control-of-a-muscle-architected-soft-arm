"""Run bend injection followed by transport, keeping each stage's outputs."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT/'reproduction/runs/figure3c/baseline-01'
if RUN.exists():
    raise FileExistsError(RUN)
RUN.mkdir(parents=True)
for stage in ['Inject','Transport']:
    command = [sys.executable, str(Path(__file__).with_name('compute.py')),
               '--stage',stage,'--output',str(RUN/stage.lower())]
    if stage == 'Transport':
        command += ['--restart',str(RUN/'inject/restart')]
    with (RUN/(stage.lower()+'.log')).open('w',encoding='utf-8') as log:
        subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)

