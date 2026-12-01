"""Bounded read-only runtime diagnostic, not an experimental result."""
import cProfile,pstats,signal,time,contextlib
from common import *
from fur.io import read_geo
from fur_final.compatibility import adapters
from fur_final.runtime import cell_buffer_cache
import fur_paper.paper_pipeline as paper
import fur_v5_1.candidates as candidates

def main():
    duration=int(sys.argv[sys.argv.index('--seconds')+1]) if '--seconds' in sys.argv else 60
    out=BASE/'profiling';out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();profile=cProfile.Profile();old_node=paper.node_pool;old_features=candidates.features;count=[0]
    def node(*args,**kwargs):
        print('NODE_POOL',args[0]['z0'],'raw',len(args[4]) if len(args)>4 else len(kwargs.get('raw',[])),flush=True);return old_node(*args,**kwargs)
    def features(*args,**kwargs):
        count[0]+=1
        if count[0]<=3 or count[0]%100==0:print('FEATURE',count[0],'elapsed',time.perf_counter()-start,flush=True)
        return old_features(*args,**kwargs)
    def stop(*args):raise TimeoutError(f'Bounded {duration}-second diagnostic; not a scientific case failure')
    paper.node_pool=node;candidates.features=features;signal.signal(signal.SIGALRM,stop);signal.alarm(duration)
    try:
        profile.enable()
        with adapters(),cell_buffer_cache() if '--cached' in sys.argv else contextlib.nullcontext():paper.prepare(read_geo(ROOT/'experiments/paper_validation/public/public_04/original/observed.geo'))
    except TimeoutError as exc:print(str(exc),flush=True)
    finally:
        profile.disable();signal.alarm(0);suffix=('_cached' if '--cached' in sys.argv else '')+('_'+str(duration) if duration!=60 else '');profile.dump_stats(out/('public04'+suffix+'.pstats'))
        with (out/('public04_profile'+suffix+'.txt')).open('w') as f:pstats.Stats(profile,stream=f).sort_stats('cumulative').print_stats(25)
        print('PROFILE SAVED',flush=True)

if __name__=='__main__':main()
