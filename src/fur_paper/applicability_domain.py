"""Pre-inference, observable information domains; never reads outcomes."""
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur_v3.candidates import coverage,line
from fur_v6.evidence_graph import aggregate
from fur_v6.evidence_semantics import EvidenceContext

DEFAULT={'horizontal_density_min':.015,'horizontal_observed_alignment_min':.25,'substitute_candidate_fraction_min':.2,'minimum_domain_area_m2':1.,'support_min':.5}

def classify(prepared,config=None):
    cfg={**DEFAULT,**(config or {})};ctx=EvidenceContext(prepared['normalized_faces'],prepared['levels']);rows=[]
    for li,l in enumerate(prepared['levels']):
        foot=shape(l['footprint']);obs=unary_union([shape(g) for g in l['observed_lines']])
        seams=unary_union([g for z,g,_,_ in ctx.horizontal if min(abs(z-l['z0']),abs(z-l['z1']))<.025]).difference(foot.boundary.buffer(.025))
        alignment=coverage(seams,obs) if seams.length else 0.;density=seams.length/max(foot.area,1.)
        cs=[prepared['candidates'][i] for i in l['candidate_ids']];vectors=[aggregate([r for r in ctx.evidence(c) if r['applicable']],c['length']) for c in cs]
        substitute=sum(max(v['cross'],v['connection'],v['opening'])>=cfg['support_min'] for v in vectors)/max(len(vectors),1)
        excluded=foot.is_empty or not foot.is_valid or foot.area<cfg['minimum_domain_area_m2']
        rich=density>=cfg['horizontal_density_min'] and alignment>=cfg['horizontal_observed_alignment_min']
        domain='Excluded' if excluded else 'A' if rich else 'B' if substitute>=cfg['substitute_candidate_fraction_min'] else 'C'
        rows.append({'floor':li,'z0':l['z0'],'z1':l['z1'],'domain':domain,'area_m2':foot.area,'seam_length_m':seams.length,'seam_density':density,'seam_observed_alignment':alignment,'substitute_candidate_fraction':substitute,'candidate_count':len(cs),'reason':'invalid basic spatial domain' if excluded else 'observed seam density and wall correspondence' if rich else 'observable applicable alternative support' if domain=='B' else 'insufficient supported alternatives; not an assertion of no missing structure'})
    return {'floors':rows,'definition':cfg,'uses_reference_or_outcomes':False,'building_domains':sorted({r['domain'] for r in rows}) if rows else ['Excluded'],'input_exclusion_reason':None if rows else 'no identifiable positive-area observed floor domain'}
