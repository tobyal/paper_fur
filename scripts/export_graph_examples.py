import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fur.io import *
from fur.knowledge_export import export_graph

manifest=load(ROOT/"data/processed/manifest.json")
c=sorted([c for c in manifest if c["split"]=="test" and c["core"]],key=lambda c:c["case_id"])[0]
records=[]
for variant in ["clean","missing_exterior_L3_S31"]:
    for method in ["CCR-Raw","CCR-Full","Geometry","Knowledge-Static","Ours-V1","Ours-NoHost"]:
        folder=ROOT/"experiments/v1"/c["case_id"]/variant/method
        prediction=load(folder/"prediction.json")
        geo=folder/"repaired.geo" if (folder/"repaired.geo").exists() else ROOT/c["clean_path"] if variant=="clean" else ROOT/"data/corrupted"/c["case_id"]/variant/"observed.geo"
        target=ROOT/"results/v1/graph_examples"/c["case_id"]/variant/method/"engineering_graph"
        target.parent.mkdir(parents=True,exist_ok=True)
        stats=export_graph(prediction,read_geo(geo),target,str(geo.relative_to(ROOT)))
        records.append({"case_id":c["case_id"],"variant":variant,"method":method,"output":str(target.relative_to(ROOT)),**stats})
dump(ROOT/"results/v1/graph_examples/index.json",records)
print("Exported",len(records),"element-level JSON and RDF/Turtle graphs",flush=True)
