"""Explicit stage runner. Default: core only; extensions require opt-in."""
import argparse,subprocess
from common import *

def call(name,*args):
    command=[sys.executable,str(Path(__file__).parent/(name+'.py')),*args];print('RUN',name,*args,flush=True);subprocess.run(command,cwd=ROOT,check=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['core','extensions','public','audit'],default='core');ap.add_argument('--enable',nargs='*',choices=['X1','X2','X3','X4','X5'],default=[]);a=ap.parse_args()
    if not (CONFIG/'protocol.json').exists():call('freeze')
    if a.stage=='core':
        call('core','--gate');call('core');call('audit_prior');call('energy','--plan');call('energy');call('envelope_controls');call('energy','--study','C3_controls');call('knowledge_checks');call('revision','--core');call('runtime_gate');call('public');call('energy','--study','C5')
    elif a.stage=='public':call('runtime_gate');call('public');call('energy','--study','C5')
    elif a.stage=='extensions':
        for study in a.enable:
            if study in ['X1','X2']:
                call('information_extensions','--study',study,'--development');call('information_extensions','--study',study)
            elif study=='X3':call('revision')
            else:call('path_models','--study',study);call('energy','--study',study)
    else:
        call('reconcile_roles');call('reconcile_physical_metrics');call('extension_audits');call('regional_geometry');call('group_semantics');call('analyze');call('paired_statistics');call('local_traces');call('public_audit');call('verify');call('qualitative');call('report');call('delivery_index');call('delivery')
