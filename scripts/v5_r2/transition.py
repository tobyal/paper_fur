"""Preserve R0 raw outputs and stop only its reconstruction dispatchers/children."""
import os,sys,signal,time,datetime,collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
if __name__=='__main__':
    targets={'run_matrix.py','parallel_tail.py','finish_when_ready.py'};processes={};parents={}
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            args=(p/'cmdline').read_bytes().split(b'\0');status=(p/'status').read_text();ppid=int(next(x.split()[1] for x in status.splitlines() if x.startswith('PPid:')));parents[int(p.name)]=ppid
            if (p/'cwd').resolve()==ROOT and any(b'scripts/v5/' in a and Path(a.decode(errors='replace')).name in targets for a in args):processes[int(p.name)]=[a.decode(errors='replace') for a in args if a]
        except (OSError,StopIteration,ValueError):continue
    stop=set(processes);changed=True
    while changed:
        more={pid for pid,ppid in parents.items() if ppid in stop}-stop;changed=bool(more);stop|=more
    for pid in sorted(stop,reverse=True):
        try:os.kill(pid,signal.SIGTERM)
        except ProcessLookupError:pass
    time.sleep(2);rows=[];errors=collections.Counter()
    for f in ROOT.glob('experiments/v5/matrix/*/*/result.json'):
        try:rows.append(load(f))
        except (OSError,json.JSONDecodeError):pass
    for f in ROOT.glob('experiments/v5/energy/*/result.json'):
        try:
            r=load(f)
            if r['status']!='ok':errors[r.get('error',str(r.get('performance',{}).get('fatal_errors')))]+=1
        except (OSError,json.JSONDecodeError):pass
    result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reason':'R2 separates operation/artifact nodes and execution identifiers; explicit post-freeze implementation correction, no parameter reselection','stopped_dispatchers':processes,'stopped_processes':sorted(stop),'preserved_results':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'original_freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'original_raw_root':'experiments/v5','new_raw_root':'experiments/v5_r2','energy_error_summary_at_transition':dict(errors)}
    dump(ROOT/'results/v5/revision_transition_r2.json',result);print({k:v for k,v in result.items() if k not in ['stopped_dispatchers','stopped_processes']})
