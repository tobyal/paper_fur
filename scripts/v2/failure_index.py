"""Index measured failures with their actual log evidence, including fixed attempts."""
import sys,json,re,collections
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def diagnostic(folder):
    p=Path(folder)/'eplusout.err'
    if not p.exists():return '',None
    lines=p.read_text(errors='replace').splitlines();chosen=[]
    for i,line in enumerate(lines):
        if '** Severe' in line or '**  Fatal' in line:chosen.extend(lines[i:i+3])
    return '\n'.join(chosen)[:3000],str(p.relative_to(ROOT))

def main():
    rows=[]
    for phase in ['development','historical','learning_benchmark','raw_m3_benchmark','full_pipeline']:
        for p in sorted((ROOT/'experiments/v2'/phase).glob('*/result.json')):
            r=load(p)
            if r['status']=='ok':continue
            evidence=r.get('error','');reason=evidence
            if (p.parent/'m4.json').exists():reason=load(p.parent/'m4.json')['audit'].get('boundary_error') or reason
            ep=r.get('performance',{}).get('source_directory');err,epfile=diagnostic(ep) if ep else ('',None)
            rows.append({'scope':phase,'case_id':r['job']['case_id'],'condition':r['job']['id'],'status':r['status'],'reason':reason,
                         'energyplus_evidence':err,'record':str(p.relative_to(ROOT)),'log':epfile or str((p.parent/'process.log').relative_to(ROOT)),'resolved_attempt':False})
    for p in sorted((ROOT/'results/v2').glob('legacy_*_*.json')):
        if p.name=='legacy_energy_results.json':continue
        r=load(p)
        if not isinstance(r,dict) or not (r.get('native_idf_error') or r.get('error')):continue
        rows.append({'scope':'legacy_native_export','case_id':r['case'],'condition':r['method'],'status':'failed','reason':r.get('native_idf_error',r.get('error')),
                     'record':str(p.relative_to(ROOT)),'resolved_attempt':False})
    path=ROOT/'results/v2/legacy_energy_results.json'
    if path.exists():
        for r in load(path):
            if r['status']=='ok':continue
            folder=r.get('performance',{}).get('source_directory');err,epfile=diagnostic(folder) if folder else ('',None)
            rows.append({'scope':'legacy_native_energy','case_id':r['case_id'],'condition':r['method'],'status':r['status'],'reason':r.get('error') or 'EnergyPlus rejected native IDF',
                         'energyplus_evidence':err,'record':str(path.relative_to(ROOT)),'log':epfile,'resolved_attempt':False})
    for r in load(ROOT/'results/v2/boundary_transform_results.json'):
        for t in r.get('transformations',[]):
            if t['status']!='ok':rows.append({'scope':'initial_current_native_export','case_id':r['case_id'],'condition':t['method'],'status':t['status'],'reason':t['error'],
                'record':f"experiments/v2/boundary_transform/{r['case_id']}/{r['method']}/result.json",'resolved_attempt':True,
                'resolution':'Isolated-process retry recorded in native_export_results.json'})
    dump(ROOT/'results/v2/failure_index.json',rows);pd.DataFrame(rows).to_csv(ROOT/'results/v2/failure_index.csv',index=False)
    print(json.dumps({'failure_records':len(rows),'scope_counts':dict(collections.Counter(r['scope'] for r in rows))}),flush=True)

if __name__=='__main__':main()
