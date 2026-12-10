"""Move loose launcher logs into case folders and update workflow references."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REP=ROOT/'reproduction'

def case_for(name):
    for case in ['figure4e_rotated','figure4e_cross','sifigure10b','sifigure11a','sifigure9','figure2c','figure2e','figure3a','figure3b','figure3c','figure4a','figure4f','figure4g','figure4i']:
        if name.startswith(case):return case
    if name.startswith('squid-'):return 'squid_tentacle'
    if name.startswith('overnight-'):return 'scheduling'
    raise ValueError(name)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    moves=[]
    for p in sorted(REP.iterdir()):
        if p.is_file() and (p.suffix=='.log' or p.name.endswith(('-batch.json','.launch.json'))):
            moves.append((p,REP/'logs'/case_for(p.name)/p.name))
    for p in sorted((REP/'runs').glob('*/*.log')):
        moves.append((p,REP/'logs'/p.parent.name/p.name))
    handoff=REP/'overnight_handoff.ps1'
    if handoff.exists():moves.append((handoff,REP/'common'/handoff.name))
    records=[]
    for src,dst in moves:
        assert src.resolve().is_relative_to(ROOT.resolve()) and dst.resolve().is_relative_to(ROOT.resolve())
        if dst.exists():raise FileExistsError(dst)
        records.append(dict(old=str(src.relative_to(ROOT)).replace('\\','/'),new=str(dst.relative_to(ROOT)).replace('\\','/'),bytes=src.stat().st_size,sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
    print('Planned files:',len(moves),'bytes:',sum(r['bytes'] for r in records))
    if not args.apply:return
    for (src,dst),record in zip(moves,records):
        dst.parent.mkdir(parents=True,exist_ok=True);src.rename(dst)
        assert hashlib.sha256(dst.read_bytes()).hexdigest()==record['sha256']
    # Explicit repository paths in documentation and tools follow moved files.
    paths=[p for p in REP.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.ps1'] and 'logs' not in p.relative_to(REP).parts and 'runs' not in p.relative_to(REP).parts]
    for p in paths:
        old=p.read_text(encoding='utf-8-sig');text=old
        for record in records:
            text=text.replace(record['old'],record['new']).replace(record['old'].replace('/','\\'),record['new'].replace('/','\\'))
        if text!=old:p.write_text(text,encoding='utf-8')
    for rel,case,batch in [('figure3a/run_local_weakness.py','figure3a','figure3a-local-weakness-batch.json'),('squid_tentacle/run_local_weakness.py','squid_tentacle','squid-local-weakness-batch.json'),('squid_tentacle/run_half_load.py','squid_tentacle','squid-half-load-batch.json')]:
        p=REP/'cases'/rel;text=p.read_text(encoding='utf-8')
        if 'LOGDIR=' not in text:
            text=text.replace('state=dict(',"LOGDIR=rep/'logs'/'"+case+"';LOGDIR.mkdir(parents=True,exist_ok=True)\nstate=dict(",1)
        text=text.replace("p=rep/'"+batch+"'","p=LOGDIR/'"+batch+"'")
        text=text.replace("logbase=rep/f'","logbase=LOGDIR/f'").replace("open(rep/f'figure3a-","open(LOGDIR/f'figure3a-")
        p.write_text(text,encoding='utf-8')
    p=REP/'common/overnight_handoff.ps1'
    if p.exists():
        text=p.read_text(encoding='utf-8').replace("('reproduction/'+$case+'-overnight-02.","('reproduction/logs/'+$case+'/'+$case+'-overnight-02.")
        text=text.replace("  $p=Start-Process", "  New-Item -ItemType Directory -Force -Path ('reproduction/logs/'+$case) | Out-Null\n  $p=Start-Process")
        text=text.replace("$times=@(","New-Item -ItemType Directory -Force -Path 'reproduction/logs/scheduling' | Out-Null\n$times=@(")
        p.write_text(text,encoding='utf-8')
    index=REP/'logs/relocation_index.json'
    if index.exists():raise FileExistsError(index)
    index.write_text(json.dumps(dict(files=records,policy='Loose launcher stdout/stderr, batch records and scheduling logs grouped by case. Existing logs already inside an individual run remain there. Raw log bytes preserved.'),indent=2),encoding='utf-8')
    (REP/'logs/README.md').write_text('# Compute and launcher logs\n\nLoose logs and batch/launch records are grouped by case. File names retain the original case and run identifiers. `relocation_index.json` maps every old path to its new path and records the original SHA-256 and byte count. Logs already inside an individual run, such as stage `inject.log`, `transport.log` and `compute.log`, remain with that run.\n\nRecent Figure3a diagnostic logs are under `figure3a/`: `dropout-diagnostic-01.*.log`, `dropout-halfstep-01.*.log` and `dropout-gyro-midpoint-01.*.log`. Batch dispatchers write future logs and state JSON to their case folder here.\n\nThe historical one-shot handoff script is `../common/overnight_handoff.ps1`; its execution records are under `scheduling/`. Its timestamps describe the recorded overnight run.\n',encoding='utf-8')
    print('Moved and verified',len(records),'files. Index:',index)

if __name__=='__main__':main()
