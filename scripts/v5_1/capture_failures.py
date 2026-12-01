"""Instrumented diagnostic replay of frozen failures; no method/config changes."""
import sys,traceback,collections
from pathlib import Path
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,sha256
from fur_v5_1.pipeline import run
from fur_v5_1.engineering import digest
from run_matrix import inputs

def overlaps(spaces):
    result=[]
    for i,a in enumerate(spaces):
        for b in spaces[i+1:]:
            height=max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0']));area=shape(a['polygon']).intersection(shape(b['polygon'])).area
            if height>0 and area>1e-9:result.append({'space_a':a['id'],'space_b':b['id'],'area_m2':area,'volume_m3':area*height})
    return result

if __name__=='__main__':
    freeze=load(ROOT/'configs/v5_1/method_freeze.json')
    for p,h in freeze['files'].items():assert sha256(ROOT/p)==h,p
    js=inputs();rows=[]
    for suite in ['independent','known']:
        path=ROOT/f'results/v5_1/{suite}_matrix.json'
        if path.exists():rows+=load(path)
    failures=[r for r in rows if r['status']=='failed' and r['method']=='RAEK-V5.1'];summaries=[]
    for r in failures:
        out=ROOT/'experiments/v5_1/failure_diagnostics_r1'/r['id'];out.mkdir(parents=True,exist_ok=True);snapshot={};captured=[]
        if (out/'diagnosis.json').exists():
            old=load(out/'diagnosis.json')
            if old.get('source_code_signature')==freeze['code_signature'] and old.get('original_error')==r['error'] and 'full_formal_spaces_unchanged_at_halted_rejection' in old:
                summaries.append(old);print(r['id'],'diagnostic replay reused',flush=True);continue
        def capture(frame,event,arg):
            filename=frame.f_code.co_filename.replace('\\','/')
            if event=='call':
                if filename.endswith('/fur_v5_1/pipeline.py') or filename.endswith('/fur_v5_1/canonical.py'):
                    frame.f_trace_lines=False;return capture
                return None
            if event=='exception' and isinstance(arg[1],Exception):
                local=frame.f_locals
                if filename.endswith('/pipeline.py') and frame.f_code.co_name=='run':
                    for key in ['formal','selected','history','transactions','levels','faces']:
                        if key in local:snapshot[key]=local[key]
                    if 'graph' in local:local['graph'].save(out/'failed_graph')
                if filename.endswith('/pipeline.py') and frame.f_code.co_name=='evaluate_goal' and isinstance(arg[1],AssertionError):
                    if 'transaction' in local:snapshot['halted_transaction']=local['transaction']
                if filename.endswith('/canonical.py') and frame.f_code.co_name=='surfaces':
                    if 'spaces' in local:captured.append({'error':repr(arg[1]),'thermal_spaces':local['spaces']})
            return capture
        try:
            sys.settrace(capture);run(load(ROOT/js[r['id']]['preparation']),load(ROOT/'configs/v5_1/evidence_model.json'),r['configuration'],out/'replay',r['method'])
            error=None
        except Exception as exc:error=repr(exc)
        finally:sys.settrace(None)
        dump(out/'failed_state.json',snapshot);dump(out/'thermal_failures.json',captured);formal=[s for ss in snapshot.get('formal',{}).values() for s in ss]
        halted=snapshot.get('halted_transaction',{});record={'id':r['id'],'original_error':r['error'],'replay_error':error,'same_error':error==r['error'],'source_code_signature':freeze['code_signature'],'formal_overlaps':overlaps(formal),'thermal_overlap_events':[{'error':v['error'],'overlaps':overlaps(v['thermal_spaces'])} for v in captured],'transaction_decisions':dict(collections.Counter(t['decision'] for t in snapshot.get('transactions',[]))),'halted_transaction':{k:halted.get(k) for k in ['id','goal','decision','affected_scope','formal_before_hash','formal_after_hash','rollback_exact','unaffected_spaces_unchanged','observed_faces_unchanged']},'full_formal_spaces_unchanged_at_halted_rejection':digest(formal)==digest(halted['full_before_spaces']) if halted and halted.get('decision')!='Commit' else None,'raw_directory':str(out.relative_to(ROOT)),'interpretation':'post-freeze diagnostic replay, not a new successful result or method revision'};dump(out/'diagnosis.json',record);summaries.append(record);print(r['id'],error,flush=True)
    dump(ROOT/'results/v5_1/failure_diagnostics.json',summaries)
