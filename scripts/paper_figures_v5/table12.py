"""One row per saved public model; distinguish upstream limits from solver results."""
from common import *
import html

def make():
    models=load(FINAL/'C5_models.json');tasks=load(FINAL/'C5_energy_execution.json');rows=[]
    for m in models:
        ts=[t for t in tasks if t['case_id']==m['case_id'] and t['condition']==m['condition'] and t['role']==m['pipeline']];assert len(ts)==2
        ok=m['status']=='ok';err=m.get('error','');limit='RuntimeBudgetExceeded' in err
        r={'Building':m['case_id'],'Input condition':m['condition'],'Pipeline':METHOD_LABELS.get(m['pipeline'],m['pipeline']),'Model status':'Completed' if ok else 'Runtime limit' if limit else 'Conversion failed','Geometry':'Valid' if m.get('geometry_valid') else 'Not reached','Semantic':'Valid' if m.get('semantic_valid') else 'Not reached','IDF':'Exported' if all(t.get('idf_exported') for t in ts) else 'Not reached'}
        for regime in ['uniform','differential']:
            t=next(t for t in ts if t['regime']==regime);r[regime.title()+' simulation']='Completed' if t.get('solver_status')=='ok' else 'Not reached' if t.get('solver_status')=='not_run' else t.get('solver_status',t['status'])
        r['Actual failure reason']=err or 'None';r['Source model ID']=m['id'];rows.append(r)
    assert len(rows)==16 and sum(r['Model status']=='Completed' for r in rows)==6
    assert sum(r[c]=='Completed' for r in rows for c in ['Uniform simulation','Differential simulation'])==12
    csvfile(OUT/'tables/Table_12_transformation_outcomes.csv',rows)
    cols=list(rows[0])[:-1];head='| '+' | '.join(cols)+' |\n|'+ '|'.join(['---']*len(cols))+'|\n'
    body=''.join('| '+' | '.join(str(r[c]).replace('|','/') for c in cols)+' |\n' for r in rows)
    pre='# Table 12. Public model transformation and simulation outcomes\n\nPaper-compatible: 4/8 models, 8/16 simulation tasks; EGKR: 2/8 models, 4/16 tasks; total: 6/16 models and 12/32 tasks. Twenty tasks were not reached because model conversion stopped upstream; they are not solver failures. Runtime limit is the saved 1800 s final compatibility attempt. Earlier interrupted runtime attempts are recorded separately in C5_application_audit.json.\n\n'
    (OUT/'tables/Table_12_transformation_outcomes.md').write_text(pre+head+body,encoding='utf-8')
    dump(OUT/'tables/Table_12_provenance.json',dict(rows=16,models_completed=6,tasks_completed=12,tasks_not_reached=20,sources=[dict(path=rel(FINAL/n),sha256=sha(FINAL/n)) for n in ['C5_models.json','C5_energy_execution.json','C5_application_audit.json']]))
    return rows

if __name__=='__main__':make()
