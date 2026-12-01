"""Scope and stop rules recorded before final-consolidation outcomes."""
from common import *
import subprocess,datetime
CASES=['1196_26_63_131_358','2193_19_54_128_409','5914_33_53_142_380']

def main():
    prior=load(ROOT/'configs/v4/frozen_protocol.json');checks={p:sha256(ROOT/p)==h for p,h in prior['files'].items()};assert all(checks.values())
    jobs=load(ROOT/'configs/v4/inputs.json');core=[j for j in jobs if j['split']=='test' and j['variant'] in ['clean','missing_interior_L3_S31'] and j['condition'] in ['H0','H3']]
    assert len(core)==46 and len({j['case_id'] for j in core})==12
    dump(CONFIG/'core_inputs.json',core)
    dev=[j for j in jobs if j['case_id']=='4205_4_24_34_118' and j['variant']=='missing_interior_L3_S31' and j['condition'] in ['H0','H3']]
    dump(CONFIG/'development_inputs.json',dev)
    protocol={'name':'Integrated-EGKR','parent_commit':'0b33a84de20c426c7e630e416c7f2a0abc384092','v4_commit':'2be1247790f4dcfed7a59b4d46d44f31edc6f498','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'core_default':True,'historical_data_previously_touched':True,'C1':{'inputs':46,'buildings':12,'methods':['CCR-Full','GeometryEvidence','Full-V4','Integrated-EGKR'],'H3':'original V4 coplanar horizontal union, not Paper R3'},
      'C2':{'evidence_roles':['A actual frozen inference','B post-reconstruction observed-geometry validation','C engineering dependency'],'interventions':['hostedBy','bounds','pairedWith'],'revision_scope':'full recomputation permissible; no local-only claim'},
      'C3':{'buildings':CASES,'conditions':['H0','H3'],'variant':'missing_interior_L3_S31','regimes':['uniform','differential'],'roles':['Reference','Observed-Partial','CCR-Full','Full-V4','Integrated-EGKR'],'tasks':54,'fixed_envelope_control':'add when envelope differs; actual recovered internal walls only'},
      'C4':{'reuse':'Paper E1 and E5B actual records; no new large experiment'},'C5':{'cases':['public_02','public_04','public_07','public_10'],'conditions':['original','controlled_missing'],'pipelines':['Paper-compatible','Integrated-EGKR'],'allowed_fixes':['empty/degenerate ray intersection','collinear fenestration vertex removal preserving polygon']},
      'thresholds':{'building_annual':.05,'zone_annual_nmae':.10,'building_sensitivity':[.01,.02,.05,.10],'zone_sensitivity':[.05,.10,.20,.30]},
      'stop_rule':'No classifier tuning, candidate search enlargement or post-outcome case replacement. Negative extensions retained separately; core unchanged.'}
    dump(CONFIG/'protocol.json',protocol)
    extensions={
      'X1':{'hypothesis':'valid observed support/conflict prevents representation-induced false walls','data':'development gate then C1 missing H0 all available historical buildings','representations':['Room','Merged','Arbitrary','Fragmented'],'guards':['Statistical-only','Support','Conflict','Both'],'support':.5,'conflict':.02,'control':'same candidates, probabilities, arrangements per representation; Flat/RDF identical rules','admission':'false wall area reduction without losing true recovery; no claimed advantage for rejecting all true walls','stop':'one frozen threshold pair only'},
      'X2':{'hypothesis':'cross-storey evidence can substitute for missing horizontal information','data':'all C1 missing buildings; H0 and H3 observed geometries, fixed-pool source-family access factorial','conditions':{'R1':['horizontal','cross'],'R2':['horizontal'],'R3':['cross'],'R4':[]},'control':'other sources constant; frozen model and candidate pool; access is not strict physical source isolation','admission':'actual recovery/separation benefit, coverage-only result labeled accordingly','stop':'no model retuning after old-dev diagnostic'},
      'X3':{'hypothesis':'dependency propagation yields consistent revision with nonempty unaffected storeys','data':'three C3 multifloor buildings','edits':['AddDirectWall','WithdrawEvidenceSupport','ChangeCrossStoreyCorrespondence'],'control':['NoUpdate','FullRecomputation','Dependency-aware'],'admission':'actual IDF/structure equality and nonempty unaffected denominator; conservative full scope disclosed','stop':'no new incremental geometry engine'},
      'X4':{'hypothesis':'observed-region task priority improves engineering result at equal acquisition budget','data':'first two C3 buildings H3','tasks':['western observed-coordinate half','eastern observed-coordinate half'],'budget_fraction':[.25,.5],'strategies':['Confidence','Geometry-Topology','Task-aware','FullReconstruction'],'control':'fixed pool/model/operations; length budget; no reference or performance used in ranking','admission':'same-budget engineering improvement with false-wall risk; no cached preprocessing saving claim','stop':'no search or new optimizer'},
      'X5':{'hypothesis':'first task-sufficient state can precede full recovery on fixed path','data':'three C3 missing H3, both regimes','states':['K0','K1','K2','K3'],'order':'complete frozen spatial closure groups, descending mean frozen probability then stable geometric key; thirds of groups','control':'fixed observed envelope; actual selected internal structures; duplicates and failures retained','admission':'measured sufficient intermediate state or informative nonmonotonicity','stop':'one predefined path, never reorder after energy outcomes'}}
    for k,v in extensions.items():dump(CONFIG/(k+'.json'),{'enabled':False,'optional_independent':True,'preregistered':True,**v})
    dump(RESULTS/'baseline_audit.json',{'v4_checks':checks,'v4_frozen_files':len(checks),'core_input_hashes':{j['id']:sha256(ROOT/j['path']) for j in core},'brief_sha256':sha256(ROOT/'references/final_consolidation/RESEARCH_BRIEF.md'),'existing_branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip()})
    print('FROZEN SCOPE',len(core),'V4 files',len(checks),flush=True)

if __name__=='__main__':main()
