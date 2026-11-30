"""Lower the supplemental independent queue priority on the shared host."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if __name__=='__main__':
    parents={};targets=set()
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            args=(p/'cmdline').read_bytes().split(b'\0');status=(p/'status').read_text();parents[int(p.name)]=int(next(x.split()[1] for x in status.splitlines() if x.startswith('PPid:')))
            if (p/'cwd').resolve()==ROOT and b'--phase' in args and b'independent' in args and any(a.endswith(b'scripts/v5_r2/run_matrix.py') for a in args):targets.add(int(p.name))
        except (OSError,ValueError,StopIteration):continue
    for _ in range(6):targets|={p for p,parent in parents.items() if parent in targets}
    changed=0
    for pid in targets:
        try:os.setpriority(os.PRIO_PROCESS,pid,10);changed+=1
        except (OSError,ProcessLookupError):pass
    print('Supplemental queue processes set to nice 10:',changed)
