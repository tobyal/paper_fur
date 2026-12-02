"""Render revised experimental figures only; never launches inference/simulation."""
import argparse
from specifications import specification
from publication import save_figure
from common import OUT,load

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--fig',nargs='+',type=int);args=a.parse_args()
    assert (OUT/'case_selection/review.json').exists(),'Complete the case/figure review before rendering'
    from reuse import reuse_record
    for n in args.fig or range(7,31):
        s=specification(n)
        if s.get('reuse_exact_v4'):reuse_record(f'results/paper_figures_v4/plot_data/Fig_{n:02}.json',s)
        else:save_figure(s)
