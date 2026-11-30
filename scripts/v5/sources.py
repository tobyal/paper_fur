"""Archive primary sources without modifying upstream code."""
import sys, subprocess, hashlib, json, concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCES=[('Graph-of-Skills','davidliuk/graph-of-skills','2026.emnlp-main.2614'),('CoG','zjukg/CoG','2026.acl-long.708'),('BYOKG-RAG','awslabs/graphrag-toolkit','2025.emnlp-main.1417'),('GraphAgent','HKUDS/GraphAgent','2025.emnlp-main.1339'),('GNN-RAG','cmavro/GNN-RAG','2025.findings-acl.856')]
def fetch(item):
    name,repo,paper=item; target=ROOT/'third_party/v5'/name;target.parent.mkdir(parents=True,exist_ok=True)
    log=ROOT/'references/v5'/f'{name}_fetch.log'
    with log.open('w') as f:
        rc=subprocess.run(['git','clone','--depth','1','https://github.com/'+repo+'.git',str(target)],stdout=f,stderr=subprocess.STDOUT).returncode if not target.exists() else 0
        pdf=ROOT/'references/v5'/f'{name}.pdf';dl=subprocess.run(['curl','-fL','--max-time','120','https://aclanthology.org/'+paper+'.pdf','-o',str(pdf)],stdout=f,stderr=subprocess.STDOUT).returncode
    return {'name':name,'repository':'https://github.com/'+repo,'paper':'https://aclanthology.org/'+paper+'/','clone_status':rc,'commit':subprocess.check_output(['git','-C',str(target),'rev-parse','HEAD'],text=True).strip() if rc==0 else None,'pdf_status':dl,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest() if dl==0 else None}
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: records=list(pool.map(fetch,SOURCES))
    (ROOT/'references/v5/source_manifest.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))
