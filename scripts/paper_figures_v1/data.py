from common import *
from geometry_rendering import state,spaces,floor,bounds
from fur.io import horizontal,vertical,wall_line
from shapely.geometry import shape
JOBS=load('configs/final_consolidation/core_inputs.json')
C3CASES=load('configs/final_consolidation/protocol.json')['C3']['buildings']
def job(case=None,condition='H3',variant='missing_interior_L3_S31'):
 return next(j for j in JOBS if j['case_id']==(case or C3CASES[0]) and j['condition']==condition and j['variant']==variant)
def raw(j,role='Full-V4',file='inference.json'):return ROOT/'experiments/v4/matrix'/j['id']/role/file
def core(j,role='Integrated-EGKR'):return BASE/'core'/j['id']/role/'state.json'
def gs(j):return BASE/'core'/j['id']/'Integrated-EGKR/graph'
def c1rows():
 rows=[]
 for r in load(FINAL/'C1_cases.json'):
  for m in r['methods']:
   rows.append(dict(case_id=r['case_id'],condition=r['condition'],variant='Clean' if r['variant']=='clean' else 'Missing',method=m['method'],**{k:v for k,v in m['metrics'].items() if not isinstance(v,(list,dict))}))
 return pd.DataFrame(rows)
def x2rows():
 rows=[]
 for r in load(FINAL/'X2_historical.json'):
  for a in r['rows']:rows.append(dict(case_id=r['id'].split('__')[0],condition=a['condition'],target_floor=a['target_floor'],target_z0=a['target_z0'],**a['metrics'],candidate_coverage=a['candidate_coverage']['candidate_coverage']))
 return pd.DataFrame(rows)
def paperrows():return pd.DataFrame(load(PAPER/'e1_independent_cases.json'))
def energies(which='C3'):
 rows=[]
 for r in load(FINAL/(which+'_comparisons.json')):
  if r['status']!='ok':continue
  for channel,m in r['metrics'].items():rows.append({**{k:r.get(k) for k in ['id','case_id','role','condition','regime','state']},'channel':channel,**m,**r['sufficiency'][channel]})
 return pd.DataFrame(rows)
def overview():
 rows=[]
 for case in sorted(set(j['case_id'] for j in JOBS)):
  j=next(j for j in JOBS if j['case_id']==case);rows.append(dict(case_id=case,dataset='Historical author models',family='Historical parametric',geometry=j['clean'],reference=j['reference'],truth='Controlled reference',freeze_relation='Previously inspected',purpose='C1 / C2 / C3 / X1-X5 (overlapping subsets)'))
 pp=paperrows()
 for case in sorted(set(pp.case_id)):
  family=pp[pp.case_id==case].building_family.iloc[0];rows.append(dict(case_id=case,dataset='Post-freeze generated',family=family,geometry=f'data/paper_validation/independent/{case}/clean.geo',reference=f'data/paper_validation/independent/{case}/reference.json',truth='Controlled reference',freeze_relation='Generated after Paper method freeze',purpose='Paper E1 / E5 (overlapping subsets)'))
 tm=load(PAPER/'task_models.json')
 for case in ['identifiability_00','identifiability_01']:
  a=next(r for r in tm if r['case_id']==case and r['role']=='Reference-Partitioned');rows.append(dict(case_id=case,dataset='Controlled ambiguity',family='Open / partitioned',geometry=a['directory']+'/state.json',reference=a['directory']+'/state.json',truth='Two stipulated physical alternatives',freeze_relation='Previously inspected',purpose='C4 / Paper E5B'))
 for case in ['public_02','public_04','public_07','public_10']:rows.append(dict(case_id=case,dataset='Public application',family=case,geometry=f'experiments/paper_validation/public/{case}/original/observed.geo',reference=None,truth='No independent structural reference',freeze_relation='Predeclared public subset; compatibility diagnosed later',purpose='C5 / Paper E6'))
 for r in rows:
  s=state(r['geometry']);ss=spaces(state(r['reference'])) if r['reference'] else [];fs=s.get('faces',[])
  r.update(geometry_sha256=sha(r['geometry']),surfaces=len(fs),storeys=len(set(round(t['z0'],3) for t in ss)) if ss else len(set(round(min(v[2] for v in f['vertices']),3) for f in fs if vertical(f))),spaces=len(ss) if ss else None,floor_area_m2=sum(t['area'] for t in ss) if ss else None,volume_m3=sum(t['volume'] for t in ss) if ss else None,internal_walls=None,graph_nodes=None)
  if r['dataset']=='Historical author models':
   j=next(j for j in JOBS if j['case_id']==r['case_id'] and j['variant']=='clean' and j['condition']=='H0');g=load(gs(j)/'knowledge.json');r['graph_nodes']=len(g['nodes'])
  if r['dataset']=='Post-freeze generated':r['internal_walls']=len(load(f'data/paper_validation/independent/{r["case_id"]}/generation.json')['interior_wall_ids'])
 return rows
def summary_bars(df,metric,category,series,title,ylabel=None,order=None,methods=None,**kw):
 cats=order or list(dict.fromkeys(df[category]));names=methods or list(dict.fromkeys(df[series]));out=[]
 for name in names:
  points=[]
  for c in cats:
   a=df[(df[category]==c)&(df[series]==name)];v=a.groupby('case_id')[metric].mean().dropna().tolist() if 'case_id' in a else a[metric].dropna().tolist();points.append(v)
  out.append(dict(name=name,y=[np.mean(v) if v else None for v in points],points=points))
 return bars(title,cats,out,ylabel or METRICS.get(metric,metric),**kw)
def audit():
 rows=overview();dump(OUT/'plot_data/dataset_inventory.json',rows);csvfile(OUT/'plot_data/dataset_inventory.csv',rows)
 old=load(FINAL/'delivery_manifest.json');dump(OUT/'source_baseline.json',{'parent_commit':PARENT,'frozen_delivery_manifest':old,'manifest_sha256':sha(FINAL/'delivery_manifest.json')})
 audit={'parent_commit':PARENT,'unique_buildings':len(rows),'counts_by_dataset':pd.DataFrame(rows).groupby('dataset').size().to_dict(),'C1_inputs':len(load(FINAL/'C1_cases.json')),'C3_buildings':C3CASES,'source_delivery_audit':load(FINAL/'delivery_audit.json'),'no_experiments_rerun':True,'drawing_only':True,'all_buildings_counted_once':len({r['case_id'] for r in rows})==len(rows),'missing_fields_policy':'NA; public geometry has no independent structural truth. Internal-wall count absent without documented classification.','notes':['C4_reused_evidence.json compares multiple corruption files in its legacy identical field; this is not the same-input Open/Partitioned check. Figure L01 independently checks the actual task-model observation path and hash.','Native zone annual energy and conservative reference-region crosswalk accounting are separate.','Large overview boards require panel reuse at journal size; independent panels have >=8 pt labels.']}
 dump(OUT/'data_audit.json',audit);return rows
