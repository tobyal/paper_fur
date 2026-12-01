"""Executable RDF evidence graph with content-addressed physical observations."""
from rdflib import RDF
from fur_v5_r3.knowledge_graph import KnowledgeGraph,K
from fur_v5_1.engineering import digest
from shapely.geometry import shape,mapping
from shapely.ops import unary_union

TYPES={'Observation','EvidenceAssertion','ApplicabilityCondition','EvidenceOrigin','EvidenceGroup','WallExistenceAssertion','StructuralHypothesis','EvidenceValidation'}
FAMILIES=['horizontal','connection','cross','opening','conflict']

def key(c):return digest([round(c['z0'],4),round(c['z1'],4),sorted([c['a'],c['b']])])[:24]

def weighted_unique_length(records,dependence=True):
    """Integral of maximum reliability on unique geometric support, not counts."""
    if not records:return 0.
    if not dependence:return sum(shape(r['geometry']).length*r['reliability'] for r in records)
    levels=sorted({float(r['reliability']) for r in records if r['reliability']>0});previous=0.;value=0.
    for w in levels:
        value+=(w-previous)*unary_union([shape(r['geometry']) for r in records if r['reliability']>=w]).length;previous=w
    return float(value)

class EvidenceGraph(KnowledgeGraph):
    def node(self,name,kind='KnowledgeAssertion',state='Unresolved',**attrs):
        if kind not in TYPES:return super().node(name,kind,state,**attrs)
        result=super().node(name,'KnowledgeAssertion',state,evidenceType=kind,**attrs)
        self.rdf.add((self.uri(name),RDF.type,K[kind]));return result

    def observation(self,identifier,geometry,origin,category):
        name='observation:'+digest([origin,geometry])[:24]
        self.node(name,'Observation','Observed',sourceIds=sorted(set(self.get(name,'sourceIds',[])+[str(identifier)])),category=category)
        self.attach(name,geometry);o='origin:'+origin;self.node(o,'EvidenceOrigin','Observed',physicalSourceKey=origin);self.link(name,'derivedFrom',o)
        return name

    def assertion(self,c):
        n='wall:'+key(c);self.node(n,'WallExistenceAssertion','Unresolved',existenceState='Unknown',physicalComponent=False);self.attach(n,c);return n

    def merge(self,c,records):
        n=self.assertion(c);changes=[]
        for r in records:
            group='group:'+digest([key(c),r['family'],r['origin']])[:24];condition=group+':condition';eid=group+':evidence';before=self.get(eid,'record')
            self.node(condition,'ApplicabilityCondition','Verified' if r['applicable'] else 'Unresolved',holds=bool(r['applicable']),criteria=r['conditions'])
            state='ValidContradiction' if r['polarity']<0 and r['applicable'] else 'ValidSupport' if r['applicable'] else 'Inapplicable'
            self.node(eid,'EvidenceAssertion','Supported' if r['applicable'] else 'Unresolved',evidenceState=state,family=r['family'],reliability=r['reliability'],polarity=r['polarity'],record=r)
            self.attach(eid,r['geometry']);self.node(group,'EvidenceGroup','Supported',family=r['family']);self.link(group,'consistsOf',eid);self.link(group,'dependsOn',eid);self.link(eid,'applicableWhen',condition);self.link(eid,'dependsOn',condition)
            o='origin:'+r['origin'];self.node(o,'EvidenceOrigin','Observed',physicalSourceKey=r['origin']);self.link(eid,'derivedFrom',o);self.link(eid,'sharesOriginWith',o)
            for observation in r['observations']:
                self.link(eid,'derivedFrom',observation);self.link(eid,'dependsOn',observation);self.link(condition,'dependsOn',observation)
            self.link(group,'contradicts' if r['polarity']<0 else 'supports',n);self.link(n,'dependsOn',group)
            valid=group+':validation';self.node(valid,'EvidenceValidation','Verified',computedFromObservedGeometry=True,conditions=r['conditions']);self.link(eid,'verifiedBy',valid)
            if before is None:changes.append({'type':'NewContradiction' if r['polarity']<0 else 'NewEvidence','node':eid})
            elif digest(before)!=digest(r):changes.append({'type':'RefinedEvidence','node':eid})
        return n,changes

    def records(self,assertions,applicability=True,polarity=True,contradiction=True):
        rows=[];seen=set()
        for n in assertions:
            for group in self.targets(n,'dependsOn'):
                sign=-1 if n in self.targets(group,'contradicts') else 1 if n in self.targets(group,'supports') else 0
                if not sign or sign<0 and not contradiction:continue
                for eid in self.targets(group,'consistsOf'):
                    if eid in seen:continue
                    seen.add(eid)
                    if self.state(eid)=='Invalidated' or any(self.state(o)=='Invalidated' for o in self.targets(eid,'dependsOn')):continue
                    conditions=self.targets(eid,'applicableWhen')
                    if applicability and (not conditions or not all(self.get(c,'holds',False) for c in conditions)):continue
                    row=self.get(eid,'record')
                    if row:
                        row={**row,'polarity':sign if polarity else 1,'evidence_node':eid};rows.append(row)
        return rows

    def vector(self,assertions,normalization,ablation=None):
        rows=self.records(assertions,applicability=ablation!='Without-Applicability',polarity=ablation!='Without-Polarity',contradiction=ablation!='Without-Contradiction')
        return aggregate(rows,normalization,dependence=ablation!='Without-Origin')

    def change_condition(self,condition,holds):
        self.set(condition,'holds',bool(holds));affected=self.invalidate(condition,'update:'+digest([condition,holds,len(self.updates)])[:16]);self.state(condition,'Verified' if holds else 'Unresolved')
        for eid in self.sources(condition,'applicableWhen'):
            self.state(eid,'Supported' if holds else 'Invalidated');self.set(eid,'evidenceState','ValidSupport' if holds else 'Invalidated')
        return affected

def aggregate(rows,normalization,dependence=True):
    result={f:0. for f in FAMILIES}
    for family in FAMILIES:
        rr=[r for r in rows if r['family']==family]
        # Explicit contradictions remain negative channels, never absence flags.
        result[family]=weighted_unique_length(rr,dependence)/max(float(normalization),1e-9)
    return result
