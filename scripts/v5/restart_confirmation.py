"""Stop only this project's confirmation workers; isolate final revision caches."""
import os,signal,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if __name__=='__main__':
    for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines()[1:]:
        parts=line.strip().split()
        if len(parts)>=3 and 'python' in parts[1] and (parts[2]=='scripts/v5/select.py' or parts[2]==str(ROOT/'scripts/v5/select.py')):os.kill(int(parts[0]),signal.SIGTERM)
    time.sleep(1);env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas'
    with open('/tmp/paper_fur_v5_confirmation_final.log','w') as f:subprocess.Popen([str(ROOT/'.venv_v2/bin/python'),'scripts/v5/select.py','--workers','12'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    print('Final confirmation uses separate directory and implementation/config hashes')
