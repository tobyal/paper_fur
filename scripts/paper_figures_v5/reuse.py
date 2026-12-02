"""Byte-exact reuse of mature V4 graphics with explicit source hashes."""
from common import *
import shutil

def reuse_record(source,spec=None):
    old=load(source);r=dict(old if spec is None else spec);outputs=[];audit=[]
    for src in old['output_paths']:
        dest=src.replace('figures/paper_v4/','figures/paper_v5/');path(dest).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path(src),path(dest));assert sha(src)==sha(dest)
        outputs.append(dest);audit.append(dict(source=src,destination=dest,sha256=sha(src)))
    r.update(source_commit=PARENT,output_paths=outputs,reuse_exact_v4=True,reuse_hashes=audit,source_files=old['source_files']+[dict(path=source,sha256=sha(source))],generation_script='scripts/paper_figures_v5/reuse.py')
    dump(OUT/'plot_data'/(r['figure_id']+'.json'),r);dump(OUT/'manifest_parts'/(r['figure_id']+'.json'),{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']});print('REUSED',r['figure_id'],flush=True);return r
