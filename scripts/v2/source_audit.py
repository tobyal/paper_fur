"""Resolve every supplied DOI and record official repository versions."""
from pathlib import Path
import re,json,hashlib,subprocess,urllib.request,urllib.parse,concurrent.futures
ROOT=Path(__file__).resolve().parents[2]
text=(ROOT/"references/v2/RESEARCH_BRIEF_V2.md").read_text(encoding="utf-8-sig")
dois=sorted(set(re.findall(r"https://doi.org/([^\s?\)\]]+)",text)))
def resolve(doi):
    try:
        url="https://api.crossref.org/works/"+urllib.parse.quote(doi,safe="")
        with urllib.request.urlopen(url,timeout=35) as response:obj=json.load(response)["message"]
        return {"doi":doi,"status":"resolved","title":obj.get("title"),"published":obj.get("published"),"author":obj.get("author"),"URL":obj.get("URL"),"link":obj.get("link",[]),"license":obj.get("license",[])}
    except Exception as e:return {"doi":doi,"status":"unresolved","error":repr(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:records=list(pool.map(resolve,dois))
(ROOT/"references/v2/source_doi_audit.json").write_text(json.dumps(records,ensure_ascii=False,indent=2))
repos=[]
for p in (ROOT/"third_party/v2").iterdir():
    if (p/".git").exists():
        repos.append({"name":p.name,"commit":subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"]).decode().strip(),"origin":subprocess.check_output(["git","-C",str(p),"remote","get-url","origin"]).decode().strip()})
(ROOT/"references/v2/upstream_versions.json").write_text(json.dumps(repos,indent=2))
print(json.dumps({"doi_count":len(records),"resolved":sum(r["status"]=="resolved" for r in records),"unresolved":[r["doi"] for r in records if r["status"]!="resolved"],"repositories":repos},indent=2),flush=True)
