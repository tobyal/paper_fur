"""Read real EnergyPlus failure messages without replacing failed measurements."""
import sys,argparse,collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='experiments/v5_r3');a=p.parse_args();rows=[]
    for file in (ROOT/a.root/'energy').glob('*/result.json'):
        r=load(file)
        if r['status']=='ok':continue
        directory=r.get('performance',{}).get('source_directory');messages=[];severe=[];fatal=[]
        if directory:
            error=Path(directory)/'eplusout.err'
            if error.exists():
                lines=error.read_text(errors='replace').splitlines();severe=[s.strip() for s in lines if '** Severe ' in s];fatal=[s.strip() for s in lines if '**  Fatal ' in s]
                messages=list(dict.fromkeys(severe[:8]+severe[-4:]+fatal))
        rows.append({'id':r['id'],'method':r['method'],'status':r['status'],'failure_stage':'comparison' if r.get('performance',{}).get('status')=='ok' else 'EnergyPlus' if directory else 'export_or_reference','error':r.get('error'),'source_directory':directory,'severe_message_count':len(severe),'fatal_messages':fatal,'messages':messages,'excerpt_policy':'first eight and last four severe messages plus every fatal message; complete error file stays on server'})
    print('failures',len(rows));print(json.dumps(rows[:4],indent=2))
    dump(ROOT/('results/v5/energy_failure_diagnosis_r0.json' if a.root=='experiments/v5' else 'results/v5/energy_failure_diagnosis.json'),rows)
