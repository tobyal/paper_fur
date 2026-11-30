#!/usr/bin/env python3
"""Cross-artifact integrity, leakage and real-simulation checks for the V2 release."""
import sys,json,collections,sqlite3,subprocess,re
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v2.pipelines.runner import code_digest

def main():
    checks=[]
    def check(name,condition,details=None):
        checks.append({'check':name,'passed':bool(condition),'details':details})
    protocol=load(ROOT/'configs/v2/frozen_protocol.json')
    check('Frozen inference digest',code_digest()==protocol['code_sha256'],code_digest())
    mismatch=[s for s,h in protocol['frozen_files'].items() if sha256(ROOT/s)!=h]
    check('Frozen source file hashes',not mismatch,mismatch)
    preserve=subprocess.run(['sha256sum','-c','references/reconstruction_frozen_sha256.txt'],cwd=ROOT,capture_output=True,text=True)
    check('V1 reconstruction hash manifest',preserve.returncode==0,preserve.stdout+preserve.stderr)
    modified=subprocess.check_output(['git','diff','--name-only','1f6d09521bbef7b37adf4ac21bbc93d4ccb06836','--','src/fur','configs/reconstruction.json','results/v1','reports/v1','figures/v1'],cwd=ROOT,text=True).splitlines()
    check('No V1 research artifacts changed from archived Git commit',not modified,modified)
    integration=load(ROOT/'results/v2/integration_checks.json');check('Integration contracts and actual annual energy',all(r['passed'] for r in integration),len(integration))
    manifest=load(ROOT/'data/processed/manifest.json');splits={r['case_id']:r['split'] for r in manifest}
    formal=[];frozen_bad=[];ids_bad=[];split_bad=[];learning=[]
    for phase,expected in [('development',1656),('historical',1599),('learning_benchmark',142),('raw_m3_benchmark',213)]:
        planned=load(ROOT/f'configs/v2/{phase}_manifest.json');found={p.parent.name:p for p in (ROOT/'experiments/v2'/phase).glob('*/result.json')}
        check(phase+' complete unique matrix',len(planned)==expected and {r['id'] for r in planned}==set(found),{'planned':len(planned),'actual':len(found)})
        for j in planned:
            if j['id'] not in found:continue
            r=load(found[j['id']]);formal.append(r)
            if r.get('job',{}).get('id')!=j['id']:ids_bad.append(j['id'])
            if j['split']!=splits[j['case_id']]:split_bad.append(j['id'])
            if phase!='development':
                # Failed early jobs predate top-level failure digest recording;
                # their completed stage files still carry the frozen digest.
                hashes=[r['code_sha256']] if r.get('code_sha256') else [load(p)['code_sha256'] for p in found[j['id']].parent.glob('m[1-7].json')]
                if not hashes or any(h!=protocol['code_sha256'] for h in hashes):frozen_bad.append(j['id'])
            if phase=='learning_benchmark' and r['status']=='ok':
                pipeline=load(found[j['id']].parent/'pipeline.json');audit=pipeline['stages']['m3']['audit']
                learning.append({'id':j['id'],'active_loaded':audit.get('all_active_tensors_loaded',audit.get('strict_checkpoint_load')),
                                 'pretrained_only':audit.get('pretrained_only'),'floors':len(audit.get('density_inputs',[])),'hash':pipeline['input_sha256']})
    check('Result identities match scheduled conditions',not ids_bad,ids_bad)
    check('Original building split preserved',not split_bad,split_bad)
    check('Post-freeze result code versions',not frozen_bad,frozen_bad)
    check('Both official learned models completed all 142 jobs',len(learning)==142 and all(r['active_loaded'] and r['pretrained_only'] and r['floors']>0 for r in learning),len(learning))
    rawjobs=load(ROOT/'configs/v2/raw_m3_benchmark_manifest.json');inputs={(r['case_id'],r['variant']):sha256(ROOT/r['input']) for r in rawjobs}
    same_input=all(r['hash']==inputs[tuple(r['id'].rsplit('__',1)[0].split('__'))] for r in learning)
    check('Raw geometric and learned comparisons use identical input bytes',same_input,len(inputs))
    kgmanifest=load(ROOT/'data/v2/knowledge/manifest.json');leaks=[];queries=0
    for c in kgmanifest:
        folder=Path(c['folder']);g=load(folder/'observed_graph.json');q=load(folder/'queries.json');ref=load(folder/'reference_kg.json');nodes={n['id']:n for n in ref['nodes']}
        triples={(e['source'],e['relation'],e['target']) for e in g['edges']};queries+=len(q)
        if any(set(n)!={'id','type'} for n in g['nodes']):leaks.append(c['case_id']+': node feature leakage')
        for t in q:
            h,r,tail=t['source'],t['relation'],t['target']
            if (h,r,tail) in triples:leaks.append(c['case_id']+': target visible')
            if r=='adjacentZone':
                if (tail,r,h) in triples:leaks.append(c['case_id']+': inverse target visible')
                for a,rel,b in triples:
                    if rel=='pairedWith' and {nodes[a].get('zone'),nodes[b].get('zone')}=={h,tail}:leaks.append(c['case_id']+': paired alias visible')
    check('Masked target, inverse and deterministic paired alias withheld; no node geometry features',not leaks,{'queries':queries,'errors':leaks})
    ultra=load(ROOT/'results/v2/ultra_results.json');check('ULTRA strict pretrained load and 24 completed buildings',ultra['strict_checkpoint_load'] and not ultra['fine_tuning'] and len(ultra['results'])==24)
    full=load(ROOT/'results/v2/full_pipeline_results.json');planned=load(ROOT/'configs/v2/full_pipeline.json')
    check('Full pipeline conditions all have terminal records',len(full)==len(planned)==161 and all(r['status']!='not_completed' for r in full),dict(collections.Counter(r['status'] for r in full)))
    check('All successful full simulations have independent reference comparison',all('energy_comparison' in r for r in full if r.get('performance',{}).get('status')=='ok'))
    refs=[load(p) for p in (ROOT/'experiments/v2/reference_energy').glob('*/result.json')]
    check('Six independent reference simulations completed',len(refs)==6 and all(r['status']=='ok' for r in refs))
    dirs={r['performance']['source_directory'] for r in full if r.get('performance',{}).get('status')=='ok'}
    dirs.update(r['state']['performance']['source_directory'] for r in refs if r['status']=='ok')
    legacy=load(ROOT/'results/v2/legacy_energy_results.json');dirs.update(r['performance']['source_directory'] for r in legacy if r['status']=='ok')
    sqlresults=[]
    for raw in sorted(dirs):
        folder=Path(raw);bad=[]
        for f in ['eplusout.sql','eplusout.err','zone_annual.csv','zone_hourly.csv.gz']:
            if not (folder/f).exists():bad.append('missing '+f)
        if not bad:
            annual=pd.read_csv(folder/'zone_annual.csv')
            if annual.empty or not (annual['count']==8760).all():bad.append('Incomplete extracted zone series')
            with sqlite3.connect(f'file:{folder}/eplusout.sql?mode=ro',uri=True) as con:
                rows=con.execute("""SELECT d.KeyValue,d.Name,COUNT(*),SUM(r.Value)/3600000.0 FROM ReportData r
                  JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex) JOIN Time t USING(TimeIndex)
                  JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
                  WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly'
                  AND d.Name IN ('Zone Ideal Loads Supply Air Total Heating Energy','Zone Ideal Loads Supply Air Total Cooling Energy')
                  GROUP BY d.KeyValue,d.Name""").fetchall()
            if len(rows)!=len(annual) or not all(r[2]==8760 for r in rows):bad.append('SQL zone counts mismatch')
            values={(r.KeyValue,r.Name):r.sum for r in annual.itertuples()}
            if not all(np.isclose(values.get((r[0],r[1]),np.nan),r[3],rtol=1e-10,atol=1e-5) for r in rows):bad.append('SQL/CSV energy sums mismatch')
            err=(folder/'eplusout.err').read_text(errors='replace')
            if '**  Fatal  **' in err:bad.append('Fatal error in claimed-success run')
        sqlresults.append({'directory':raw,'passed':not bad,'errors':bad})
    check('Actual SQL: every exported heating/cooling zone has 8760 hours and matching energy totals',all(r['passed'] for r in sqlresults),{'unique_simulations':len(sqlresults),'failures':[r for r in sqlresults if not r['passed']]})
    crossbad=[]
    for r in full:
        if not r.get('energy_comparison'):continue
        obj=load(Path(r['directory'])/'energy_comparison.json');weights=np.array(obj['crosswalk']['weights'])
        if not np.all(weights.sum(axis=1)<=1.00001):crossbad.append(r['directory']+': overlap weights')
        for channel,values in obj['building_and_zone'].items():
            mapped=sum(z['crosswalk_predicted_kwh'] for z in obj['zone_metrics'] if z['channel']==channel)
            if not np.isclose(mapped+values['unmapped_predicted_kwh'],values['predicted_kwh'],rtol=1e-9,atol=1e-5):crossbad.append(r['directory']+': conservation '+channel)
    check('Every energy crosswalk conserves mapped plus unmapped prediction energy',not crossbad,crossbad)
    exports=load(ROOT/'results/v2/native_export_results.json');check('Current native export records complete and version separated',len(exports)==24 and all(r.get('audit',{}).get('idf_version')=='26.1' for r in exports if r['status']=='ok'))
    ifc=load(ROOT/'results/v2/ifc_compatibility.json');check('IFC pilot validation, partial scope explicit',not ifc['validation_errors'] and bool(ifc['omitted_information']) and 'not a complete' in ifc['scope'])
    broken=[]
    for file in (ROOT/'reports/v2').glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if '://' not in target and not target.startswith('#') and not (file.parent/target.split('#')[0]).exists():broken.append(str(file.relative_to(ROOT))+': '+target)
    check('Report relative artifact links resolve',not broken,broken)
    dump(ROOT/'results/v2/energy_sql_audit.json',sqlresults)
    result={'passed':all(c['passed'] for c in checks),'checks':checks,'counts':{'formal_geometry':len(formal),'learning':len(learning),'knowledge_queries':queries,'full_pipeline':len(full),'unique_successful_simulations_audited':len(dirs)}}
    dump(ROOT/'results/v2/final_audit.json',result);print(json.dumps(result,ensure_ascii=False,indent=2))
    if not result['passed']:raise SystemExit(1)

if __name__=='__main__':main()
