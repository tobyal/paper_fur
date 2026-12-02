"""Render revised experimental figures only; never launches inference/simulation."""
import argparse
from specifications import specification
from publication import save_figure
from common import OUT,load

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--fig',nargs='+',type=int);args=a.parse_args()
    assert (OUT/'case_selection/review.json').exists(),'Complete the case/figure review before rendering'
    for n in args.fig or range(7,31):save_figure(specification(n))
