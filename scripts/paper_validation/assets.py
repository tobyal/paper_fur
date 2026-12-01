"""Stage 1: immutable asset, reference and public-case audits before outcomes."""
import sys,traceback,collections,xml.etree.ElementTree as ET
from pathlib import Path
from common import ROOT,load,dump,sha256,digest,reference_quality,csvfile
from fur.io import read_geo,vertical,horizontal
from fur_v3.candidates import storeys,horizontal_polygon,normalize,coverage
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fur.topology import space_record,relations

def main():
    import subprocess
    parent='5db8b0874d6546d4088eae8ae9a51deb086be365'
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==parent
    frozen={}
    for folder in ['fur','fur_v2','fur_v3','fur_v4','fur_v5','fur_v5_r2','fur_v5_r3','fur_v5_1','fur_v6']:
        for p in (ROOT/'src'/folder).rglob('*.py'):frozen[str(p.relative_to(ROOT))]=sha256(p)
    for p in (ROOT/'configs').rglob('*.json'):
        if 'paper_validation' not in str(p):frozen[str(p.relative_to(ROOT))]=sha256(p)
    dump(ROOT/'configs/paper_validation/parent_assets.json',{'parent_commit':parent,'files':frozen})
    js=load(ROOT/'configs/v6/learning_inputs.json');refs=[]
    for case,j in sorted({j['case_id']:j for j in js}.items()):refs.append({'case_id':case,'domain':j['domain'],'split':j['split'],'reference':j['reference'],**reference_quality(load(ROOT/j['reference']))})
    dump(ROOT/'results/paper_validation/reference_audit.json',refs)
    rows=[]
    for i in range(1,16):
        folder=ROOT/f'data/raw/extracted/{i}/__temp';r={'case_id':f'public_{i:02}','public_index':i,'source':'TransformationTestingDataset Figshare v1, additional numbered building archive','independent_reference_available':False,'provenance_limit':'numbered public design model; XML/out.geo are supplied transformation outputs, not independently verified ground truth','files':{p.name:sha256(p) for p in folder.iterdir() if p.is_file()},'path':str(next(folder.glob('*_in.geo')).relative_to(ROOT))}
        try:
            faces=read_geo(ROOT/r['path']);norm,na=normalize(faces);ls=storeys(norm)
            invalid=[f['id'] for f in faces if horizontal(f) and not horizontal_polygon(f).is_valid]
            oblique=sum(not horizontal(f) and not vertical(f) for f in faces);total=sum(l['footprint'].area for l in ls)
            seams=[]
            for l in ls:
                pp=[horizontal_polygon(f) for f in norm if horizontal(f) and min(abs(f['vertices'][0][2]-l['z0']),abs(f['vertices'][0][2]-l['z1']))<.025]
                seams.append(unary_union([p.boundary for p in pp]).difference(l['footprint'].boundary.buffer(.03)).length)
            xml=ET.parse(next(folder.glob('*topology.xml'))).getroot();ss=[]
            for s in xml.findall('space'):
                if s.findtext('is_void')=='True':continue
                pts=[list(map(float,p.text.split())) for p in s.findall('boundary/pt')]
                if len(pts)<3:continue
                z0=pts[0][2];p=Polygon([v[:2] for v in pts]);ss.append(space_record(s.findtext('id'),p,z0,z0+float(s.findtext('height'))))
            qa=reference_quality({'spaces':ss})
            r.update(status='audited',faces=len(faces),storeys=len(ls),area_m2=total,nonplanar_or_sloped_count=oblique,horizontal_invalid_faces=invalid,horizontal_seam_m=sum(seams),supplied_output_quality=qa,eligible=bool(ls) and len(ls)<=8 and oblique/max(len(faces),1)<.05 and sum(seams)>.1)
            out=ROOT/'data/paper_validation/public'/r['case_id'];out.mkdir(parents=True,exist_ok=True)
            dump(out/'supplied_output_NOT_TRUTH.json',{'spaces':ss,'adjacency':relations(ss),'provenance':'author conversion output; evaluation accuracy prohibited'})
            if not r['eligible']:r['exclusion_reason']='basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected'
        except Exception as exc:r.update(status='audit_failed',eligible=False,exclusion_reason=repr(exc),traceback=traceback.format_exc())
        rows.append(r)
    eligible=sorted([r for r in rows if r['eligible']],key=lambda r:(r['faces'],r['public_index']))
    import numpy as np
    chosen=[eligible[i]['case_id'] for i in np.unique(np.round(np.linspace(0,len(eligible)-1,min(4,len(eligible)))).astype(int))] if eligible else []
    for r in rows:
        r['selected']=r['case_id'] in chosen
        if r['eligible']:r['selection_reason']='pre-outcome complexity quantiles over eligible public cases' if r['selected'] else 'eligible; not selected by prespecified complexity quantiles'
    dump(ROOT/'results/paper_validation/public_case_audit.json',rows)
    dump(ROOT/'configs/paper_validation/public_case_selection.json',{'selected':chosen,'policy':'four complexity quantiles of geometrically eligible cases; no Paper-RAEK outputs exist','accuracy_policy':'no verified independent truth; qualitative validation and actual solver only','audit_sha256':sha256(ROOT/'results/paper_validation/public_case_audit.json')})
    # Fix duplicate historical energy summaries using unique IDF/weather/engine
    # content, not repeated experiment memberships. Do not rerun any V4 solver.
    candidates=list((ROOT/'experiments/v4').rglob('result.json'));energy=[]
    for p in candidates:
        try:
            r=load(p)
            if 'performance' in r and isinstance(r['performance'],dict):energy.append((p,r))
        except Exception:pass
    unique={};members=[]
    for p,r in energy:
        perf=r['performance'];idf=r.get('idf_sha256') or perf.get('idf_sha256');w=perf.get('weather_sha256');e=perf.get('engine_sha256')
        if not (idf and w and e):
            source=perf.get('source_directory')
            sp=Path(source)/'simulation_result.json' if source else None
            if sp and sp.exists():q=load(sp);idf=idf or q.get('idf_sha256');w=w or q.get('weather_sha256');e=e or q.get('engine_sha256')
        if idf and w and e:
            sig=digest([idf,w,e]);unique.setdefault(sig,{'signature':sig,'idf_sha256':idf,'weather_sha256':w,'engine_sha256':e,'status':perf.get('status'),'members':[]});unique[sig]['members'].append(str(p.relative_to(ROOT)))
        else:members.append(str(p.relative_to(ROOT)))
    dump(ROOT/'results/paper_validation/v4_unique_simulation_audit.json',{'record_files_scanned':len(candidates),'energy_memberships':len(energy),'unique_verified_simulations':list(unique.values()),'unverifiable_memberships':members,'policy':'exact input hashes only; no new solver executions; do not pool repeated memberships as independent simulations'})
    print('ASSETS',len(frozen),'reference issues',[r['case_id'] for r in refs if not r['valid']],'public selected',chosen,'V4 unique',len(unique),'unverifiable',len(members),flush=True)

if __name__=='__main__':main()
