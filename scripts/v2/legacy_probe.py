#!/usr/bin/env python3
"""Run the archived paper implementation in a separate, writable package copy."""
import sys,shutil,json,traceback,time,types,argparse,builtins
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def main():
    p=argparse.ArgumentParser();p.add_argument('--case',default='4205_4_24_34_118');p.add_argument('--method',default='BTG');a=p.parse_args()
    source=ROOT/'third_party/moosas_paper';isolated=ROOT/'third_party/v2/legacy_runtime/MoosasPy'
    if not isolated.exists():shutil.copytree(source,isolated)
    # Only the legacy installation path is adapted in the isolated source.
    file=isolated/'IO/_idf.py';text=file.read_text();text=text.replace('C:/EnergyPlusV23-1-0',str(ROOT/'third_party/energyplus'));file.write_text(text)
    result={'case':a.case,'method':a.method,'source':'archived paper reproduction package, isolated copy','status':'failed','compatibility':'Windows path separators normalized at file-open boundary; geometry algorithm unchanged'};start=time.perf_counter()
    original_open=builtins.open
    def portable_open(file,*args,**kwargs):
        if isinstance(file,(str,Path)):file=str(file).replace(chr(92),'/')
        return original_open(file,*args,**kwargs)
    builtins.open=portable_open
    try:
        sys.path.insert(0,str(isolated.parent))
        import MoosasPy
        from MoosasPy.geometry.spaceGen import BTGSpaceGeneration,CCRSpaceGeneration
        model=MoosasPy.transform(str(ROOT/'data/processed'/a.case/'clean.geo'),method={'BTG':BTGSpaceGeneration,'CCR':CCRSpaceGeneration}[a.method])
        import pygeos
        from shapely import wkt
        sys.path.insert(0,str(ROOT/'src'))
        from fur.topology import space_record,relations
        from fur.evaluate import evaluate
        spaces=[]
        for s in model.spaceList:
            if s.is_void():continue
            polygon=wkt.loads(pygeos.to_wkt(s.force_2d())).buffer(0)
            if polygon.geom_type=='Polygon' and polygon.area>=1 and s.topLevel-s.level>=.5:spaces.append(space_record(s.id,polygon,s.level,s.topLevel))
        reference=json.loads((ROOT/'data/ground_truth'/a.case/'reference.json').read_text())
        result.update(status='ok',all_spaces=len(model.spaceList),spaces=len(spaces),metrics=evaluate({'spaces':spaces,'adjacency':relations(spaces)},reference))
        folder=ROOT/'experiments/v2/legacy'/a.case/a.method;folder.mkdir(parents=True,exist_ok=True)
        MoosasPy.saveModel(model,str(folder/'native_model.ttl'))
        (folder/'spaces.json').write_text(json.dumps(spaces))
        try:
            from MoosasPy.IO import modelToFile
            reloaded=MoosasPy.loadModel(str(folder/'native_model.ttl'))
            modelToFile(reloaded,str(folder/'native.idf'));result['native_idf']='exported_after_KG_roundtrip'
        except Exception as error:result['native_idf_error']=str(error)
    except Exception as error:result.update(error=str(error),traceback=traceback.format_exc())
    result['seconds']=time.perf_counter()-start;out=ROOT/'results/v2'/f'legacy_{a.case}_{a.method}.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)

if __name__=='__main__':main()
