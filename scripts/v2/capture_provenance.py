"""Capture fixed code, runtime and downloaded artifact provenance without secrets."""
import sys,subprocess,platform,hashlib,json,difflib,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur.simulation import ENERGYPLUS,WEATHER

def command(args):return subprocess.check_output(args,cwd=ROOT,text=True,stderr=subprocess.STDOUT).strip()

def main():
    out=ROOT/'references/v2';patches=out/'adaptation_patches';patches.mkdir(parents=True,exist_ok=True)
    repos=[]
    for folder in sorted((ROOT/'third_party/v2').iterdir()):
        if (folder/'.git').exists():repos.append({'name':folder.name,'commit':command(['git','-C',str(folder),'rev-parse','HEAD']),
                                                 'origin':command(['git','-C',str(folder),'remote','get-url','origin'])})
    dump(out/'upstream_versions.json',repos)
    for name in ['CAGE','PolyRoom']:
        p=ROOT/f'third_party/v2/inference_adapters/{name}/adaptation.patch'
        if p.exists():shutil.copy2(p,patches/(name+'.patch'))
    original=ROOT/'third_party/moosas_paper/IO/_idf.py';adapted=ROOT/'third_party/v2/legacy_runtime/MoosasPy/IO/_idf.py'
    if adapted.exists():(patches/'legacy_idf.patch').write_text(''.join(difflib.unified_diff(original.read_text().splitlines(True),adapted.read_text().splitlines(True),fromfile='archived/IO/_idf.py',tofile='isolated/IO/_idf.py')))
    weights=[]
    for folder in [ROOT/'third_party/v2/weights',ROOT/'third_party/v2/ULTRA/ckpts']:
        for p in sorted(folder.rglob('*')):
            if p.is_file():weights.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha256(p)})
    dump(out/'weights_sha256.json',weights)
    for env,label in [('.venv_v2','geometry'),('.venv_dl_v2','learning')]:
        (out/f'environment_{label}_lock.txt').write_text(command([str(ROOT/env/'bin/python'),'-m','pip','freeze'])+'\n')
    dump(out/'execution_environment.json',{'python':sys.version,'platform':platform.platform(),'gpu':command(['nvidia-smi','--query-gpu=name,memory.total,driver_version','--format=csv,noheader']),
        'energyplus':{'path':str(ENERGYPLUS),'sha256':sha256(ENERGYPLUS),'version':command([str(ENERGYPLUS),'--version'])},
        'weather':{'path':str(WEATHER),'sha256':sha256(WEATHER)},'frozen_protocol':load(ROOT/'configs/v2/frozen_protocol.json')['code_sha256'],
        'scope':'Captures package versions and artifact digests; excludes credentials, SSH config and environment variables.'})
    print(json.dumps({'repositories':len(repos),'weight_files':len(weights),'weight_bytes':sum(r['bytes'] for r in weights)}),flush=True)

if __name__=='__main__':main()
