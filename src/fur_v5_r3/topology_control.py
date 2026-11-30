"""Single topology acquisition pass before spatial/engineering validation; no failure loop."""
import copy,time,hashlib,json
from pathlib import Path
from fur.io import dump
from fur_v3.pipeline import add_selected
from fur_v3.knowledge_reasoning import finish
from .adaptive_recovery import StoreyContext
from .knowledge_refinement import execute as refine
from .knowledge_graph import KnowledgeGraph,import_engineering,engineering_view

def run(prepared,model,config,out,method='Topology-Driven-Recovery',intervention=None):
    start=time.perf_counter();out=Path(out);out.mkdir(parents=True,exist_ok=True)
    scope=hashlib.sha256(json.dumps(prepared['normalized_faces'],sort_keys=True).encode()).hexdigest()[:16]
    final=KnowledgeGraph(scope);contexts=[];traces=[];global_candidates=copy.deepcopy(prepared['candidates']);selected=[];faces=copy.deepcopy(prepared['normalized_faces']);all_spaces=[]
    for li in range(len(prepared['levels'])):
        c=StoreyContext(prepared,li,model,config,'Without-Refinement',scope);g=c.graph;r=c.reasoner;r.resolve(c.key('pool'))
        g.save(out/f'level_{li}/initial')
        if method not in ['Independent-Selection','Fixed-pool-GEKR','Separator-set','Local-Adaptive','Building-Routing','Fixed-Workflow']:
            goal=c.recovery_goal('initial_recovery',['horizontal','cross','continuity','opening'])
            if intervention=='remove_cross':g.unlink(c.key('initial_recovery:cross'),'produces',goal)
            elif intervention=='replace_cross_precondition':
                c.node('unavailable_neighbor','Evidence','Unresolved');g.link(c.key('initial_recovery:cross'),'requires',c.key('unavailable_neighbor'))
            if method=='Scheduler-Backward':
                for operation in g.sources(goal,'produces'):g.set(operation,'priority',1)
            if method in ['Adaptive-Operations','Without-Dependency','Scheduler-Flat']:
                # Flat ranking, no recursive prerequisite acquisition or OR fallback.
                ops=g.sources(goal,'produces');ops=sorted(ops,key=lambda n:(-g.get(n,'priority'),n))
                if ops:r.execute(ops[0],('flat_priority',))
            elif method in ['Forward-Dependency','Scheduler-Forward']:r.forward(goal)
            else:r.resolve(goal)
        r.resolve(c.key('topology'))
        if c.topology['gaps']:
            from shapely.geometry import shape
            gap=max(c.topology['gaps'],key=lambda x:x['importance'])
            c.target_geometries=[shape(g.geom(gap['goal']))]
            goal=c.recovery_goal('topology_acquisition',['topology','continuity','cross'],gap['importance'])
            for operation in g.sources(goal,'produces'):g.link(operation,'produces',gap['goal'])
            r.resolve(gap['goal']);c.target_geometries=None
        r.resolve(c.key('validity'))
        c.before_refinement={'selected':list(c.selected),'spaces':copy.deepcopy(c.spaces),'candidates':len(c.level['candidate_ids'])}
        feedback=refine(c) if method not in ['Local-Adaptive','Building-Routing','Fixed-Workflow','Forward-Dependency'] else []
        all_spaces+=c.spaces
        added_faces=[f for f in c.faces if f['id'] not in {x['id'] for x in faces}];faces+=added_faces
        mapping={i:i for i in range(c.initial_count)}
        for i in c.level['candidate_ids']:
            if i>=c.initial_count:
                cand=copy.deepcopy(c.candidates[i]);cand['id']=len(global_candidates);mapping[i]=cand['id'];global_candidates.append(cand)
        selected += [mapping[i] for i in c.selected]
        g.save(out/f'level_{li}/final');final.rdf+=g.rdf;final.geometry.update(g.geometry)
        trace={'storey':li,'final_level':c.level,'arrangement':c.arrangement,'diagnosis':c.diagnosis,'domain_changes':c.domain_changes,'envelope':c.envelope_records,'initial_candidates':[i for i in c.level['candidate_ids'] if i<c.initial_count],
               'final_candidates':c.level['candidate_ids'],'candidate_global_ids':mapping,'candidates':[c.candidates[i] for i in c.level['candidate_ids']],'selected':c.selected,'probabilities':c.probabilities,'topology':c.topology,'hypotheses':c.hypotheses,
               'before_refinement':c.before_refinement,'feedback':feedback,'validation':c.validation,'reasoning':r.trace,'operations':r.records,'spent':r.spent,'budget':r.budget,'updates':g.updates,'unresolved_goals':[n for n in g.names('KnowledgeGoal') if not g.available(n)]}
        dump(out/f'level_{li}/trace.json',trace);traces.append(trace);contexts.append(c)
    faces=add_selected(faces,global_candidates,selected)
    # The actual geometry/engineering library writes results into RDF. The BEM view is read back.
    (out/'engineering').mkdir(parents=True,exist_ok=True)
    from .operation_registry import OperationRegistry
    from .dependency_reasoner import DependencyReasoner
    result_holder={}
    def assemble_engineering():
        ss=[space for c in contexts for space in final.geom(c.key('spaces'))]
        state,audit=finish(ss,faces,out/'engineering');import_engineering(final,state);result_holder.update(state=state,audit=audit)
        return {'spaces':len(state['spaces']),'boundaries':len(state['boundaries']),'knowledge_validation':audit['knowledge']['geometry_constraint_violation_rate']}
    registry=OperationRegistry(final);registry.register('engineering_assembly',[c.key('spaces') for c in contexts]+[c.key('hosts') for c in contexts],['final_engineering'],assemble_engineering,blueprint='whole_building_engineering')
    assembler=DependencyReasoner(final,registry);assert assembler.resolve('final_engineering'),'Local prerequisites for whole-building engineering are unresolved'
    state,audit=result_holder['state'],result_holder['audit']
    for n in final.names('Entity'):
        if n.startswith('engineering:'):final.link(n,'generatedBy','engineering_assembly')
    try:
        state=engineering_view(final);view_error=None
    except Exception as error:view_error=repr(error)
    final.save(out/'final_graph')
    record={'method':method,'state':state,'engineering':audit,'selected':selected,'candidates':global_candidates,'inference':{'levels':traces},'seconds':time.perf_counter()-start,
            'operation_count':sum(len(t['operations']) for t in traces)+len(assembler.records),'assembly_operations':assembler.records,'hypothesis_count':sum(t['hypotheses']['evaluated_hypotheses'] for t in traces),
            'new_candidates':len(global_candidates)-len(prepared['candidates']),'rdf_bem_view_error':view_error,'intervention':intervention,'geometry_authority':'final_graph/knowledge.ttl + geometry_registry.json'}
    dump(out/'inference.json',record);return record
