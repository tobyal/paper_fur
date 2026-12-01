"""Implementation correction: A decision dependencies vs B validation links.

No physical geometry is changed. Existing real simulations are retained only
after authoritative RDF readback gives the identical engineering state.
"""
from common import *
from fur_final.knowledge import separate_roles
from fur_v5_r3.knowledge_graph import engineering_view
from fur_v3.simulation import export
from fur.io import read_geo
from fur_final.compatibility import adapters

def main():
    rows=[]
    priorfile=RESULTS/'knowledge_role_reconciliation.json'
    prior={r['directory']:r for r in load(priorfile)['graphs']} if priorfile.exists() else {}
    folders=list((BASE/'core').glob('*/Integrated-EGKR/graph'))+list((BASE/'public').glob('*Integrated-EGKR/model/graph'))+list((BASE/'X3').glob('*/*/*/model/graph'))
    for folder in folders:
        g=graph_from(folder);before=engineering_view(g);old=sha256(folder/'knowledge.ttl');count=separate_roles(g)
        withdrawal='WithdrawEvidenceSupport' in str(folder)
        if withdrawal:
            conditions=[n for n in g.names('KnowledgeAssertion') if n.endswith(':condition') and g.get(n,'holds') is False]
            for c in conditions:g.invalidate(c,'posthoc_applicability_revision');g.state(c,'Unresolved','actual condition false')
        after=engineering_view(g);assert digest(before)==digest(after)
        stale=sum(g.available(e['source']) and g.state(e['target'])=='Invalidated' for e in g.snapshot()['edges'] if e['relation']=='dependsOn');assert stale==0
        key=str(folder.relative_to(ROOT))
        if key in prior and count==0:
            assert old==prior[key]['after_rdf_sha256'],'Unexpected graph modification since audited reconciliation'
            rows.append(prior[key])
        else:
            g.save(folder);rows.append({'directory':key,'before_rdf_sha256':old,'after_rdf_sha256':sha256(folder/'knowledge.ttl'),'moved_B_validation_links':count,'engineering_readback_identical':True,'active_to_invalid_dependency_edges':stale})
        if withdrawal:
            mode=folder.parents[1];revision=mode.parent;record=load(revision/'result.json');output=mode/'export_reconciled'
            with adapters(empty_intersections=False):idf,_=export(after,read_geo(revision/'observed.geo'),output,'uniform')
            modekey=mode.name;assert sha256(idf)==record['outputs'][modekey]['idf_sha256'];record['outputs'][modekey]['stale_dependency_edges']=stale;record['outputs'][modekey]['role_reconciliation_idf_equal']=True;dump(revision/'result.json',record)
    dump(RESULTS/'knowledge_role_reconciliation.json',{'reason':'B post-reconstruction validation must not be labeled as an actual causal input to A frozen structural decision; actual A dependence retained, B kept via validatedBy','structural_method_changed':False,'graphs':rows})
    # Reassemble compact revision inventory after the actual graph/IDF checks.
    rev=[]
    for folder in sorted((BASE/'X3').iterdir()):
        rr=[load(p) for p in sorted(folder.glob('*/result.json'))];dump(folder/'results.json',rr);rev+=rr
    dump(RESULTS/'X3_revisions.json',rev);print('RECONCILED',len(rows),'unchanged engineering states',flush=True)

if __name__=='__main__':main()
