"""A/B/C evidence roles are explicit; knowledge assembly never reselects walls."""
from shapely.geometry import shape
from fur_v3.candidates import line
from fur_v5_1.engineering import assemble,digest
from fur_v6.evidence_graph import EvidenceGraph,key
from fur_v6.evidence_semantics import EvidenceContext

def separate_roles(g):
    """Posthoc validation is not an input dependency of the frozen decision."""
    changed=0
    for n in g.names('WallExistenceAssertion'):
        for group in list(g.targets(n,'dependsOn')):
            if n in g.targets(group,'supports') or n in g.targets(group,'contradicts'):
                g.unlink(n,'dependsOn',group);g.link(n,'validatedBy',group);changed+=1
        for actual in g.targets(n,'usedByDecision'):g.link(n,'dependsOn',actual)
    return changed

def integrate(p,r,architectural_spaces):
    g=EvidenceGraph(digest(p['normalized_faces'])[:16]);selected=set(r['selected'])
    g.node('input','Observation','Observed',geometryDigest=digest(p['normalized_faces']),scope='observed input; no reference geometry')
    # B queries are bounded and explicitly post hoc. All A assertions persist.
    queried=sorted(selected)+[i for i in range(len(p['candidates'])) if i not in selected][:3]
    ctx=EvidenceContext(p['normalized_faces'],p['levels'],g);validation=[]
    for i,c in enumerate(p['candidates']):
        n=g.assertion(c);a='actual:'+key(c)
        g.node(a,'EvidenceAssertion','Supported',evidenceRole='A',frozenFeatures=c['features'],candidateSourceFamilies=c['sources'],probability=r['probabilities'][i],exactOriginalObservationAssociation='unknown: original feature generation did not persist full source IDs')
        g.link(a,'dependsOn','input');g.link(n,'usedByDecision',a)
        if i in queried:
            rr=ctx.evidence(c,['horizontal','connection','cross','opening','conflict']);g.merge(c,rr)
            for record in rr:validation.append({'candidate':i,'family':record['family'],'applicable':record['applicable'],'polarity':record['polarity'],'role':'B'})
        g.state(n,'Supported' if i in selected else 'Unresolved','frozen_full_v4_selection')
        g.set(n,'existenceState','AcceptedForReconstruction' if i in selected else 'Unresolved');g.set(n,'selectedInCurrentModel',i in selected);g.set(n,'notIndependentPhysicalProof',True)
        if i in selected:
            face='face:v3_candidate_'+str(i);g.node(face,'Entity','Inferred',engineeringType='Face',originalId='v3_candidate_'+str(i));g.link(face,'dependsOn',n)
    for name in g.names('EvidenceAssertion'):
        if not name.startswith('actual:'):g.set(name,'evidenceRole','B');g.set(name,'usedInOriginalInference',False)
    separate_roles(g)
    state,audit,g=assemble(architectural_spaces,r['state']['faces'],g)
    for s in architectural_spaces:
        name='architectural:'+s['id'];poly=shape(s['polygon'])
        for i in selected:
            c=p['candidates'][i]
            if abs(c['z0']-s['z0'])<.025 and poly.boundary.intersection(line(c).buffer(.001,cap_style=2)).length>.02:
                g.link(name,'dependsOn','wall:'+key(c));g.link(name,'boundedByPhysical','face:v3_candidate_'+str(i))
    mappings=[]
    for s in state['spaces']:
        for a in architectural_spaces:
            dz=min(a['z1'],s['z1'])-max(a['z0'],s['z0'])
            overlap=shape(a['polygon']).intersection(shape(s['polygon'])).area*max(0,dz)
            if overlap>1e-6:
                g.link('engineering:'+s['id'],'dependsOn','architectural:'+a['id']);mappings.append({'thermal':s['id'],'architectural':a['id'],'overlap_m3':overlap})
    for b in state['boundaries']:
        n='engineering:'+b['name'];g.link(n,'dependsOn','engineering:'+b['zone'])
        if b.get('derived_from'):g.link(n,'dependsOn','engineering:'+b['derived_from'])
    for task in ['annual_heating','annual_cooling']:
        name='task:'+task;g.node(name,'KnowledgeGoal','Unresolved',evidenceRole='C',scope='whole-building dependency, not individual-wall thermal sensitivity')
        for s in state['spaces']:g.link(name,'dependsOn','engineering:'+s['id'])
    audit['integration']={'queried_posthoc_candidates':len(queried),'total_candidates':len(p['candidates']),'selected_assertions':len(selected),'unselected_are_unresolved':True,'architecture_to_thermal':mappings,'validation_records':validation}
    return state,audit,g
