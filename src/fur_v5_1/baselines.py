"""Explicit V4/V5 mechanism adapters sharing the frozen V5.1 foundation.

No frozen parent file is modified. Candidate acquisition is repaired while the
R3 dependency scheduler, independent shortcut, search and refinement are kept.
"""
import copy,time
from pathlib import Path
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from fur.io import ROOT,load,dump
from fur_v3.pipeline import add_selected
from fur_v3.joint_reconstruction import optimize as optimize_v4
from fur_v4.reasoning import rescore
from fur_v5_r3.adaptive_recovery import StoreyContext
from fur_v5_r3.knowledge_refinement import execute as refine
from fur_v5_r3.knowledge_graph import KnowledgeGraph
from .cell_view import build,partition,spaces
from .candidates import node_pool,query_raw
from .evidence import predict
from .engineering import assemble,digest
from .canonical import finish as canonical_finish

class RepairedContext(StoreyContext):
    def op_partition(self):
        result=super().op_partition();self.cumulative_hypotheses=getattr(self,'cumulative_hypotheses',0)+self.hypotheses['evaluated_hypotheses'];return result
    def op_seed(self):
        fresh=node_pool(self.level,self.candidates,self.faces,self.all_levels)
        self.level['candidate_ids']=[]
        for c in fresh:
            c['id']=len(self.candidates);self.candidates.append(c);self.level['candidate_ids'].append(c['id'])
        return super().op_seed()
    def op_classify(self):
        self.probabilities=predict(self.candidates,self.model)
        for i in self.level['candidate_ids']:
            self.graph.set(self.key(f'assertion:{i}'),'probability',float(self.probabilities[i]));self.graph.state(self.key(f'assertion:{i}'),'Supported' if self.probabilities[i]>=self.model['threshold'] else 'Unresolved','common_evidence_model')
        return {'candidate_count':len(self.level['candidate_ids']),'calibration':'common frozen V5.1 model; no source-specific probability override'}
    def op_cells(self):
        self.arrangement=build(self.level,self.candidates);self.graph.attach(self.key('cells'),self.arrangement)
        return {'cells':len(self.arrangement['cells']),'coverage_error_m2':self.arrangement['coverage_error_m2']}
    def op_boundaries(self):
        state,audit=canonical_finish(self.spaces,self.faces);self.boundaries=state['boundaries'];self.pairing_failures=audit['geometry']['paired_geometry_errors'];self.graph.attach(self.key('boundaries'),self.boundaries)
        return {'boundaries':len(self.boundaries),'pairing_failures':self.pairing_failures,'scope':'actual storey geometry; building interfaces assembled afterward'}
    def acquire(self,kind):
        if self.reasoner.budget-self.reasoner.spent<12:return {'added':[],'source':kind,'reason':'downstream reserve','_state':'Unresolved'}
        d=self.diagnosis['information'];app={'continuity':bool(d['wall']['dangling_endpoints']),'topology':bool(self.topology['gaps']),
            'horizontal':d['horizontal']['seam_length']>.1,'cross':d['cross_storey']['layout_similarity']>=.7,'opening':bool(d['opening']['unhosted'])}
        if not app.get(kind,False):
            result={'added':[],'source':kind,'applicable':False,'_state':'Unresolved'};self.additions.append(result);return result
        region=mapping(unary_union(self.target_geometries)) if self.target_geometries else self.level['footprint']
        target={'type':'GeometricConnection' if kind in ['continuity','topology'] else 'StructuralHypothesis','region':region,'anchors':d['wall']['dangling_endpoints']}
        raw=query_raw(self.level,self.faces,self.all_levels,kind,target);fresh=node_pool(self.level,self.candidates,self.faces,self.all_levels,raw,target)
        old={digest([c['a'],c['b']]) for i,c in enumerate(self.candidates) if i in self.level['candidate_ids']};novel=sum(digest([c['a'],c['b']]) not in old for c in fresh)
        added=[]
        if novel:
            self.level['candidate_ids']=[]
            for c in fresh:
                c['id']=len(self.candidates);self.candidates.append(c);added.append(c['id']);self.level['candidate_ids'].append(c['id']);self.register_candidate(c['id'])
            self.graph.attach(self.key('pool'),fresh);self.graph.invalidate(self.key('pool'),self.key('update:'+str(len(self.additions))));self.graph.state(self.key('pool'),'Inferred','common_noding')
        result={'added':added,'novel_geometry_pieces':novel,'source':kind,'applicable':True,'_state':'Supported' if novel else 'Unresolved'};self.additions.append(result);return result

def repaired_v5(prepared,model,config,out):
    final=KnowledgeGraph(digest(prepared['normalized_faces'])[:16]);ss=[];cs=[];selected=[];faces=copy.deepcopy(prepared['normalized_faces']);traces=[]
    parent=load(ROOT/'configs/v5/protocol.json');parent.update(operation_budget=config['operation_budget'],hypothesis_budget=config['hypothesis_budget'],threshold=model['threshold'])
    for li in range(len(prepared['levels'])):
        c=RepairedContext(prepared,li,model,parent,'RAEK-V5',final.scope);r=c.reasoner;r.resolve(c.key('pool'))
        goal=c.recovery_goal('initial_recovery',['horizontal','cross','continuity','opening']);r.resolve(goal);r.resolve(c.key('validity'))
        c.before_refinement={'selected':list(c.selected),'spaces':copy.deepcopy(c.spaces),'candidates':len(c.level['candidate_ids'])};feedback=refine(c)
        ss+=c.spaces;mapping_ids={}
        for i in c.level['candidate_ids']:
            cand=copy.deepcopy(c.candidates[i]);mapping_ids[i]=len(cs);cand['id']=len(cs);cs.append(cand)
        selected += [mapping_ids[i] for i in c.selected if i in mapping_ids]
        seen={f['id'] for f in faces};faces += [f for f in c.faces if f['id'] not in seen]
        c.graph.save(out/f'level_{li}/final');final.rdf+=c.graph.rdf;final.geometry.update(c.graph.geometry)
        traces.append({'storey':li,'operations':r.records,'reasoning':r.trace,'hypotheses':c.hypotheses,'evaluated_hypotheses':getattr(c,'cumulative_hypotheses',0),'feedback':feedback,'diagnosis':c.diagnosis,'spent':r.spent,'additions':c.additions})
    state,audit,final=assemble(ss,add_selected(faces,cs,selected),final)
    return state,audit,final,cs,selected,{'levels':traces,'adapter':'R3 scheduler/search/refinement; common precision, calibration, scoped dedup and canonical boundaries'},sum(len(t['operations']) for t in traces)

def run(prepared,model,config,out,method):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();cs=prepared['candidates'];p=predict(cs,model);selected=[];ss=[];traces=[];operation_count=0
    if method=='Repaired-RAEK-V5':state,audit,g,cs,selected,details,operation_count=repaired_v5(prepared,model,config,out)
    else:
        faces=prepared['faces']
        if method=='CCR-Full':ss=copy.deepcopy(prepared['initial_spaces']);traces.append({'route':'official CCR full preparation reused','no_added_walls':True})
        elif method=='GeometryEvidence':
            from fur_v2.m3_space.native import reconstruct
            selected=[i for i,pr in enumerate(p) if pr>=model['threshold']];faces=add_selected(faces,cs,selected);ss,ca=reconstruct(faces,'ccr',{},out);traces.append(ca);operation_count=1
        else:
            protocol=load(ROOT/'configs/v3/protocol.json');protocol['hypothesis_budget_per_storey']=config['hypothesis_budget'];weights=load(ROOT/'configs/v4/reasoning_selection.json')['selected_config']
            for li,l in enumerate(prepared['levels']):
                domain=shape(l['footprint']);covered=unary_union([shape(s['polygon']) for s in l['initial_spaces']]);reliable=min(l['initial_reliability'].values(),default=0)>.98
                if method=='Adaptive-Routing' and reliable and covered.intersection(domain).area/max(domain.area,1e-9)>.98:
                    ss+=copy.deepcopy(l['initial_spaces']);traces.append({'storey':li,'route':'preserve_initial_CCR'});continue
                a=build(l,cs)
                if method=='Adaptive-Routing':ids=[i for i in l['candidate_ids'] if p[i]>=model['threshold']];chosen=partition(a,ids);chosen['selected']=ids;trace={'route':'floor_Cell','selected':ids}
                else:
                    _,base=optimize_v4(a,cs,p,protocol,'GEKR',faces);chosen,trace=rescore(base,a,cs,p,weights);trace['route']='V4_joint_Cell';trace['evaluated_hypotheses']=base['evaluated_hypotheses']
                selected+=chosen['selected'];ss+=spaces(a,chosen['labels'],f'baseline_{li}');traces.append(trace);operation_count+=1
            faces=add_selected(faces,cs,selected)
        state,audit,g=assemble(ss,faces);details={'levels':traces}
    g.save(out/'final_graph');record={'method':method,'state':state,'engineering':audit,'selected':selected,'candidates':cs,'inference':details,
        'operation_count':operation_count+1,'hypothesis_count':sum(t.get('evaluated_hypotheses',1) for t in details.get('levels',[])),
        'seconds':time.perf_counter()-start,'geometry_authority':'RDF final_graph; architectural and numerical thermal representations separately versioned'}
    dump(out/'inference.json',record);return record
