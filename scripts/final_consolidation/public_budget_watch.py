"""Bound the two explicitly named final C5 compatibility attempts."""
import os,signal,time,subprocess
from common import *

def main():
    assert len(sys.argv)==5,'pid key pid key required'
    jobs=[(int(sys.argv[i]),sys.argv[i+1]) for i in [1,3]];limit=1800
    dump(CONFIG/'C5_runtime_budget.json',{'seconds_per_final_attempt':limit,'adopted_after_runtime_diagnostics':True,'not_initial_preregistration':True,'scope':[key for pid,key in jobs],'reason':'finite public compatibility scope after preserved long-running attempts and exact operation-cache gates; no scientific rule changes','failure_meaning':'computability limit, not evidence of incorrect structure'})
    pending=dict(jobs)
    while pending:
        for pid,key in list(pending.items()):
            out=BASE/'public'/key
            if (out/'result.json').exists():del pending[pid];continue
            proc=Path('/proc')/str(pid)
            if not proc.exists():raise RuntimeError(f'Process {pid} exited without a model result; inspect preserved logs')
            cmd=(proc/'cmdline').read_bytes().replace(b'\0',b' ').decode();assert 'public.py --one '+key in cmd;assert os.getpgid(pid)==pid
            elapsed=int(subprocess.check_output(['ps','-p',str(pid),'-o','etimes='],text=True))
            if elapsed<limit:continue
            os.killpg(pid,signal.SIGTERM);time.sleep(2)
            try:os.killpg(pid,signal.SIGKILL)
            except ProcessLookupError:pass
            if (out/'result.json').exists():del pending[pid];continue
            case,condition,pipeline=key.split('__');path=ROOT/'experiments/paper_validation/public'/case/condition/'observed.geo'
            row={'id':key,'case_id':case,'condition':condition,'pipeline':pipeline,'status':'failed','failure_stage':'inference_or_assembly' if (out/'prepared.json').exists() else 'preparation','error':f'RuntimeBudgetExceeded: final compatibility attempt exceeded {limit} seconds','computability_limit_not_structural_inaccuracy':True,'input_sha256':sha256(path),'observation_path':str(path.relative_to(ROOT)),'directory':str((out/'model').relative_to(ROOT)),'accuracy_claim':False,'seconds':elapsed,'raw_partial_outputs_retained':True}
            dump(out/'runtime_budget_failure.json',row);dump(out/'result.json',row);print('BUDGET',key,elapsed,flush=True);del pending[pid]
        if pending:time.sleep(15)
    print('C5 bounded attempts concluded',flush=True)

if __name__=='__main__':main()
