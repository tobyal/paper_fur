"""Read-only inventory of real objects for qualitative case selection."""
from data import *
from knowledge_rendering import dtype

def inspect():
    rows=[]
    for case in C3CASES:
        j=job(case);g=load(gs(j)/'knowledge.json');reg=load(gs(j)/'geometry_registry.json')
        ns={n['id']:n for n in g['nodes']};ee=g['edges']
        for n in g['nodes']:
            if not n['id'].startswith('wall:') or not n.get('selectedInCurrentModel'):continue
            geom=reg.get(n.get('geometryRef'),{})
            if not all(k in geom for k in ['a','b']):continue
            length=float(np.linalg.norm(np.array(geom['b'])-geom['a']))
            decision=[ns[e['target']] for e in ee if e['source']==n['id'] and e['relation']=='usedByDecision']
            validators=[ns[e['target']] for e in ee if e['source']==n['id'] and e['relation']=='validatedBy']
            spatial=[ns[e['source']] for e in ee if e['target']==n['id'] and dtype(ns[e['source']])=='ArchitecturalSpace']
            bnodes=[]
            for v in validators:
                bnodes.extend(ns[e['target']] for e in ee if e['source']==v['id'] and e['relation'] in ['consistsOf','dependsOn'] and ns[e['target']].get('evidenceRole')=='B')
            rows.append(dict(case_id=case,node_id=n['id'],geometry=geom,length=length,decision=decision,validators=validators,spatial=spatial,bnodes=bnodes))
    dump(OUT/'case_selection/recovered_assertion_inventory.json',rows)
    print('Assertions:',len(rows))
    for case in C3CASES:
        a=sorted([r for r in rows if r['case_id']==case],key=lambda r:(-len(r['spatial']),-r['length']))
        print(case,[(r['node_id'],round(r['length'],3),r['geometry'].get('z0'),len(r['spatial']),len(r['bnodes'])) for r in a[:8]])
    if rows:print('FULL_EXAMPLE',json.dumps(max(rows,key=lambda r:r['length']))[:12000])
    print('JOINT_EXAMPLE',json.dumps(load(OUT/'extracted/Fig_16_actual_example.json'))[:1800])
    print('RELATIONS',json.dumps(load(FINAL/'C2_knowledge_checks.json'))[:2500])
    for n in [17,25,29]:
        r=load(f'results/paper_figures_v3/plot_data/Fig_{n:02}.json')
        print('FIG',n,[(p['kind'],p.get('path'),p.get('title'),list(p.keys())) for p in r['panels']][:3])
if __name__=='__main__':inspect()
