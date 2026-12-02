"""Build figures from existing artifacts only: --stage audit|D|R|Q|K|E|S|L|A|X|tables|atlas|all."""
from common import *
import argparse,importlib
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--stage',default='all');ap.add_argument('--only');a=ap.parse_args()
 if a.stage=='rerender':
  for f in sorted((OUT/'manifest_parts').glob('*.json')):
   r=load(f)
   if a.only and r['figure_id']!=a.only and not r['figure_id'].startswith(a.only):continue
   data=load(r['plot_data_path']);cols=round(r['width_mm']/25.4/3.58)
   figure(r['figure_id'],r['title'],r['priority'],r['contribution'],r['experiment'],data['panels'],r['caption'],r['supported_claim'],r['interpretation_limit'],r['selection_rule'],r['statistical_unit'],cols,sources=r['source_files'],status=r['generation_status'])
  return
 if a.stage in ['audit','all']:
  from data import audit
  audit()
 modules={'D':'datasets','R':'reconstruction','Q':'quantitative','K':'knowledge_rendering','E':'energy_figures','S':'sufficiency','L':'limits','A':'applications','X':'extensions','tables':'tables','atlas':'atlas'}
 for stage,module in modules.items():
  if a.stage in [stage,'all']:importlib.import_module(module).make(a.only)
if __name__=='__main__':main()
