"""Replace only the orchestration parent; its finite matrix children continue."""
import os,sys,signal,datetime,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import dump,sha256
if __name__=='__main__':
    pid=int(sys.argv[1]);args=Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0');assert args[:2]==[b'.venv_v2/bin/python',b'scripts/v5/execute_frozen.py']
    children=[int(p.name) for p in Path('/proc').iterdir() if p.name.isdigit() and (p/'status').exists() and f'PPid:\t{pid}\n' in (p/'status').read_text(errors='replace')]
    os.kill(pid,signal.SIGTERM)
    dump(ROOT/'results/v5/orchestration_handoff.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'terminated_parent':pid,'continuing_children':children,'reason':'Preserve running frozen matrix; relaunch cache-aware final pipeline after all matrix workers finish with R1 provenance stage and 24 energy workers','freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'inference_changed':False})
    print('Orchestration parent replaced; matrix children continue:',children)
