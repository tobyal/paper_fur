from common import *
from copy import deepcopy
IDS='D01 D03 D04 D05 R01 R02 R03 R04 R05 Q01 Q02 Q03 Q04 Q05 Q07 K01 K02 K03 K04 K05 K07 E01 E02 E03 E04 E06 S01 S02 S03 S04 L01 L02 A01 A02 A03 A04 X01 X02 X03 X04'.split()
OLD=ROOT/'results/paper_figures_v1'
def old(fid):return deepcopy(load(OLD/'plot_data'/(fid+'.json'))['panels'])
def meta(fid):return load(OLD/'manifest_parts'/(fid+'.json'))
def restyle(p):
 p=deepcopy(p)
 if p['kind'] in ['bars','hbars']:
  if p['kind']=='bars':p['kind']='dots'
 if p['kind']=='graph' and not p['graph'].get('connected'):
  from knowledge_rendering import repair_graph
  p['graph']=repair_graph(p['graph'])
 if p['kind']=='geom3d' and p.get('storey_only'):p['mode']='cutaway'
 p.pop('rotation',None)
 return p
def emit(fid,panels,changes,checks,remaining='',ncols=2,title=None,caption=None,auxiliary=None):
 from captions import CAPTIONS
 caption=CAPTIONS[fid]
 if fid=='R01':title='Reconstruction across distinct historical buildings'
 m=meta(fid);src=m['source_files']+[OLD/'plot_data'/(fid+'.json'),OLD/'manifest_parts'/(fid+'.json')];panels=[restyle(p) for p in panels]
 item=figure(fid,title or m['title'],m['priority'],m['contribution'],m['experiment'],panels,caption or m['caption'],m['supported_claim'],remaining or m['interpretation_limit'],m['selection_rule'],m['statistical_unit'],ncols,src)
 dump(OUT/'revision_parts'/(fid+'.json'),dict(figure_id=fid,v1_problems=PROBLEMS.get(fid,'重复柱图、灰色透明模型或信息层级不清；详见逐图检查记录。'),v2_changes=changes,data_checks=checks,remaining_limits=remaining or m['interpretation_limit'],structural_redesign=True,scientific_correction=fid in ['D01','D05','R02','R03','R04','R05','Q01','Q04','Q07','K03','K07','E04','E06','S02','S04','L01','A01','A03','A04','X02','X03','X04'],outputs=item['output_paths']))
 return item
PROBLEMS={'R03':'R3/R4 只有不同观测输入，候选和最终结构仅展示同一个 C1 输出，不能构成条件对照。','R02':'观测与重建图均叠加强调实线，可能被误读为观测已存在或最终已接受；候选片段与整墙未区分。','K01':'三元组泳道重复绘制节点，没有形成真实网络。','K03':'A/B/C 分图割裂，容易混淆事后几何验证与原始决策依据。','E04':'缺少 Observed；原生分区与参考映射负荷混用；全楼色标压缩局部误差差异。','E06':'2193 的零映射值缺少无空间重叠说明；0.1 m 候选片段可能被误读为完整墙。','A01':'用几何面的起始标高数指称楼层；公开模型没有独立结构真值。','Q07':'建筑编号连线暗示顺序；守卫并行条件可能被误读为串行漏斗。'}
