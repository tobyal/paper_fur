import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from shapely.geometry import box
from fur.topology import space_record
from fur.simulation import make_surfaces

def test_interzone_boundaries_are_reciprocal_and_split():
    spaces=[space_record("a",box(0,0,10,5),0,3),space_record("b",box(0,5,5,10),0,3),
            space_record("c",box(5,5,10,10),0,3),space_record("d",box(0,0,10,5),3,6)]
    surfaces=make_surfaces(spaces)
    named={s["name"]:s for s in surfaces}
    paired=[s for s in surfaces if s["outside"]=="Surface"]
    assert len(paired)==8
    for s in paired:
        mate=named[s["outside_object"]]
        assert mate["outside_object"]==s["name"]
        assert mate["zone"]!=s["zone"]

def test_overlapping_spaces_rejected():
    import pytest
    spaces=[space_record("a",box(0,0,5,5),0,3),space_record("b",box(4,0,8,5),0,3)]
    with pytest.raises(ValueError,match="Overlapping"):
        make_surfaces(spaces)


def test_cache_provenance_resolves_to_raw_completed_run(tmp_path):
    import json
    from fur.simulation import resolve_simulation_source
    original=tmp_path/"original"
    cached=tmp_path/"cached"
    for folder in [original,cached]:
        folder.mkdir()
        (folder/"in.idf").write_text("Version,23.1;")
        (folder/"hourly.csv").write_text("heating_kwh\n1\n")
    (original/"eplusout.err").write_text("EnergyPlus Completed Successfully")
    (original/"simulation_result.json").write_text(json.dumps({"status":"ok","runtime_seconds":12.5}))
    (cached/"simulation_result.json").write_text(json.dumps({"status":"ok","simulation_executed":False,"source_simulation_dir":str(original)}))
    source,result=resolve_simulation_source(cached)
    assert source==original.resolve()
    assert result["runtime_seconds"]==12.5
    (cached/"hourly.csv").write_text("heating_kwh\n2\n")
    import pytest
    with pytest.raises(ValueError,match="inconsistent"):
        resolve_simulation_source(cached)
