"""Preserve pre-freeze debugging runs, then restart with corrected invalidation semantics."""
import os,signal,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if __name__=='__main__':
    for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines()[1:]:
        pieces=line.strip().split()
        if len(pieces)>=3 and 'python' in pieces[1] and pieces[2]=='scripts/v5/select.py':os.kill(int(pieces[0]),signal.SIGTERM)
    time.sleep(1)
    for name in ['development','confirmation']:
        source=ROOT/'experiments/v5'/name;target=ROOT/'experiments/v5'/(name+'_pre_invalidation_fix')
        if source.exists():assert not target.exists();source.rename(target)
    env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas'
    with open('/tmp/paper_fur_v5_develop.log','w') as f:subprocess.Popen([str(ROOT/'.venv_v2/bin/python'),'scripts/v5/develop.py','--workers','12'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    print('Preserved debugging runs; restarted development')
