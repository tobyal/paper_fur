"""Reference quality is assessed independently of reconstruction outcomes."""
from collections import defaultdict
from shapely.geometry import shape
from common import ROOT,load,dump

def audit(jobs):
    rows=[]
    for case,j in sorted({j['case_id']:j for j in jobs}.items()):
        ss=load(ROOT/j['reference'])['spaces'];overlaps=[]
        for i,a in enumerate(ss):
            for b in ss[i+1:]:
                dz=min(a['z1'],b['z1'])-max(a['z0'],b['z0'])
                if dz<=.01:continue
                area=shape(a['polygon']).intersection(shape(b['polygon'])).area
                if area>.01:overlaps.append({'a':a['id'],'b':b['id'],'area_m2':area,'height_m':dz,'volume_m3':area*dz})
        rows.append({'case_id':case,'reference':j['reference'],'spaces':len(ss),'overlaps':overlaps,'reference_valid':not overlaps,'policy':'preserve original reference; mark geometry/topology metrics unscorable when thermal volumes overlap; no reconstruction repair or truth correction'})
    return rows

if __name__=='__main__':
    rows=audit(load(ROOT/'configs/v6/learning_inputs.json'));dump(ROOT/'results/v6/reference_audit.json',rows);print('REFERENCE AUDIT',len(rows),[r for r in rows if not r['reference_valid']],flush=True)
