#!/usr/bin/env python3
"""Build V3 from immutable experiment files. No experiment runner is imported."""
import argparse
from specifications import specification
from publication import save_figure
from common import dump,OUT

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fig',nargs='+',type=int);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for n in args.fig or range(1,31):
        spec=specification(n)
        if args.check:
            dump(OUT/'specifications'/(spec['figure_id']+'.json'),spec)
            print('SPEC',spec['figure_id'],len(spec['panels']),'panels',flush=True)
        else:save_figure(spec)

if __name__=='__main__':main()
