"""Actual C5 export/window counts and trace-based failure locations."""
import re
from common import *
from fur.io import read_geo

def main():
    models=load(RESULTS/'C5_models.json');energy=load(RESULTS/'C5_energy_execution.json');out=[]
    for model in models:
        row={k:model[k] for k in ['id','case_id','condition','pipeline','status']}
        observed=read_geo(ROOT/model['observation_path']);row['observed_opening_faces']=sum(f['category']==1 for f in observed)
        row['last_project_trace_frames']=re.findall(r'File "([^\n]*?/src/[^\n]*?)", line (\d+), in ([^\n]+)',model.get('traceback',''))[-4:]
        attempts=sorted((ROOT/model['directory']).parent.glob('runtime_attempt_*.json'));row['interrupted_runtime_attempts']=[load(p) for p in attempts]
        row['exports']=[]
        for e in energy:
            if (e['case_id'],e['condition'],e['role'])!=(model['case_id'],model['condition'],model['pipeline']):continue
            er={'id':e['id'],'status':e['status'],'solver_status':e['solver_status'],'idf_exported':e['idf_exported']}
            if e['idf_exported']:
                folder=ROOT/e['raw_directory'];state=load(folder/'state.json');text=(folder/'model.idf').read_text();fixes=load(folder/'compatibility.json')
                count=len(re.findall(r'^\s*FenestrationSurface:Detailed\s*,',text,re.MULTILINE|re.IGNORECASE))
                assert count==len(state['windows'])
                assert all(f['geometry_preserved'] and f['after']<=4 for f in fixes)
                er.update(canonical_windows=len(state['windows']),actual_idf_windows=count,window_count_preserved=True,collinear_window_fixes=len(fixes),all_fixed_polygons_preserved=True,idf_sha256=sha256(folder/'model.idf'))
            row['exports'].append(er)
        out.append(row)
    dump(RESULTS/'C5_application_audit.json',out);print('PUBLIC EXPORT/FAILURE AUDIT',len(out),flush=True)

if __name__=='__main__':main()
