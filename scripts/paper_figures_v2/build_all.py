"""Read-only redraw. Never invokes inference, fitting, tuning or EnergyPlus."""
import argparse
from revision import *
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--figures',nargs='+',default=IDS);parser.add_argument('--check',action='store_true');a=parser.parse_args()
 if a.check:
  import revision,traceback
  def inspect(fid,panels,changes,checks,**kw):
   dump(OUT/'drafts'/(fid+'.json'),dict(panels=panels,changes=changes,checks=checks,options=kw));print('CHECK',fid,len(panels),flush=True)
  revision.emit=inspect
 failures=[]
 for fid in a.figures:
  assert fid in IDS
  module={'D':'geometry_figures','R':'geometry_figures','Q':'quantitative','K':'knowledge_figures','E':'energy_figures','S':'other_figures','L':'other_figures','A':'other_figures','X':'other_figures'}[fid[0]]
  if a.check:
   try:__import__(module).make(fid)
   except Exception:traceback.print_exc();failures.append(fid)
  else:__import__(module).make(fid)
 if failures:raise RuntimeError('Specification checks failed: '+', '.join(failures))
if __name__=='__main__':main()
