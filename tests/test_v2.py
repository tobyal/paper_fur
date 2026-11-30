import sys,copy
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from fur.topology import space_record

def fixture_faces():
    from fur_v2.common.geometry import add_walls
    slab=lambda z:{'id':f'slab_{z}','category':0,'normal':[0,0,1],'holes':{},'vertices':[[0,0,z],[10,0,z],[10,10,z],[0,10,z]]}
    faces=[slab(0),slab(3)]
    return add_walls(faces,[{'a':a,'b':b,'z0':0,'z1':3} for a,b in [([0,0],[10,0]),([0,0],[0,10]),([0,10],[10,10]),([0,5],[10,5])]])

def test_exterior_recovery_preserves_observed_partition(tmp_path):
    from fur_v2.m2_recovery import run
    from fur_v2.m3_space import polygon_spaces
    faces=fixture_faces();saved=copy.deepcopy(faces);repaired,audit=run(faces,'exterior',{},tmp_path)
    spaces,_=polygon_spaces(repaired)
    assert faces==saved
    assert len(spaces)==2 and sum(s['area'] for s in spaces)==100
    assert all(c['a'][0]==10 and c['b'][0]==10 for c in audit['candidates'])

def test_geometry_tolerance_reaches_real_operation(tmp_path):
    from fur_v2.m1_geometry import run
    faces=fixture_faces();wall=faces[3]
    for v in wall['vertices']:v[0]+=.3
    small,_=run(faces,'snap',{'tolerance_m':.1},tmp_path)
    large,_=run(faces,'snap',{'tolerance_m':.6},tmp_path)
    assert small[3]['vertices'][0][0]==.3
    assert large[3]['vertices'][0][0]==0

def test_overlap_energy_crosswalk_conserves_split_merge(monkeypatch):
    from fur_v2.evaluation import energy
    pred=[space_record('merged',Polygon([(0,0),(2,0),(2,1),(0,1)]),0,3)]
    ref=[space_record('left',Polygon([(0,0),(1,0),(1,1),(0,1)]),0,3),space_record('right',Polygon([(1,0),(2,0),(2,1),(1,1)]),0,3)]
    def arrays(path,spaces):return {k:np.full((len(spaces),8760),2. if len(spaces)==1 else 1.) for k in ['heating','cooling']}
    monkeypatch.setattr(energy,'zone_arrays',arrays)
    result=energy.compare(pred,ref,'pred','ref')
    assert result['crosswalk']['merged_prediction_zones']==1
    assert result['unmatched_reference_count']==1
    assert result['building_and_zone']['heating']['crosswalk_annual_zone_nmae']==0
    assert result['building_and_zone']['heating']['unmapped_predicted_kwh']==0

def test_kg_boundary_pairs_are_consumed_and_validated(tmp_path):
    from fur_v2.m4_topology import run
    from fur_v2.m5_knowledge import build_kg
    from fur_v2.m6_transformation import kg_geometry
    from fur_v2.m3_space import polygon_spaces
    spaces,_=polygon_spaces(fixture_faces(),cell=True)
    state,_=run(spaces,fixture_faces(),'projection',{},tmp_path);kg=build_kg(state)
    pair=next(e for e in kg['edges'] if e['relation']=='pairedWith');kg['edges'].remove(pair)
    import pytest
    with pytest.raises(ValueError,match='nonreciprocal'):kg_geometry(kg)

def test_frozen_inference_modules_do_not_load_reference_data():
    root=Path(__file__).resolve().parents[1]/'src/fur_v2'
    for name in ['m1_geometry','m2_recovery','m3_space','m4_topology','m5_knowledge','m6_transformation','m7_simulation']:
        for file in (root/name).rglob('*.py'):
            text=file.read_text()
            assert 'data/ground_truth' not in text and 'data/processed' not in text and 'truth_path' not in text
