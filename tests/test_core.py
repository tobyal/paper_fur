import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from shapely.geometry import box
from fur.topology import space_record,relations
from fur.evaluate import evaluate
from fur.knowledge import repair

def horizontal(x0,y0,x1,y1,z,identifier):
    return {"id":identifier,"category":0,"normal":[0,0,1],"holes":{},
            "vertices":[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]]}

def wall(a,b,identifier):
    return {"id":identifier,"category":0,"normal":[0,1,0],"holes":{},
            "vertices":[[*a,0],[*b,0],[*b,3],[*a,3]]}

def seam_building():
    faces=[horizontal(0,0,5,5,z,f"left_{z}") for z in [0,3]]
    faces += [horizontal(5,0,10,5,z,f"right_{z}") for z in [0,3]]
    faces += [wall(a,b,str(i)) for i,(a,b) in enumerate([((0,0),(10,0)),((10,0),(10,5)),((10,5),(0,5)),((0,5),(0,0))])]
    return faces

def test_floor_tessellation_is_not_a_partition():
    faces=seam_building()
    out,audit=repair(faces)
    assert audit["selected"] == []
    assert len(out)==len(faces)

def test_missing_envelope_has_observed_evidence():
    faces=seam_building()[:-1]
    out,audit=repair(faces)
    assert audit["selected"]
    assert audit["closure_fraction"]==1
    assert all(audit["candidates"][i]["eligible"] for i in audit["selected"])

def test_long_collinear_floor_seam_is_not_a_missing_wall():
    faces=seam_building()+[wall((5,0),(5,2),"short_partition")]
    _,audit=repair(faces)
    assert audit["selected"]==[]

def test_perfect_geometry_and_independent_zone_ids():
    a=[space_record("a",box(0,0,5,5),0,3),space_record("b",box(5,0,10,5),0,3)]
    b=[space_record("x",box(0,0,5,5),0,3),space_record("y",box(5,0,10,5),0,3)]
    m=evaluate({"spaces":a,"adjacency":relations(a)},{"spaces":b,"adjacency":relations(b)})
    for metric in ["space_f1","adjacency_f1","boundary_1lsb_area_f1","shared_2lsb_area_f1","aligned_graph_similarity"]:
        assert m[metric]==1

def test_failed_model_stays_in_denominator():
    ref=[space_record("a",box(0,0,5,5),0,3),space_record("b",box(5,0,10,5),0,3)]
    m=evaluate({"spaces":[],"adjacency":[]},{"spaces":ref,"adjacency":relations(ref)})
    assert m["space_f1"]==0
    assert m["adjacency_f1"]==0
    assert m["area_relative_error"]==1
