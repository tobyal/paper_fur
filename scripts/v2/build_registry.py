"""Machine-readable implemented methods and all supplied literature candidates."""
import sys,re,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def main():
    methods=[]
    def add(module,name,kind,source,mechanism,limits='',status='implemented'):
        methods.append({'method_id':f'{module}.{name}','module':module,'method':name,'implementation_type':kind,'source':source,'mechanism':mechanism,
            'limitations':limits,'implementation_status':status,'input':{'m1':'observed B-rep faces','m2':'normalized observed faces','m3':'observed or recovered faces','m4':'spaces and observed faces','m5':'typed engineering graph / geometric evidence','m6':'spaces or engineering KG','m7':'executable IDF'}[module],
            'output':{'m1':'normalized faces and coordinate audit','m2':'candidate evidence, selected walls, repaired faces','m3':'3D extruded space polygons','m4':'adjacency, explicit paired boundary patches, window hosts','m5':'relations, validation, scores and feedback','m6':'IDF or IFC interchange artifact','m7':'SQL, ERR, annual/hourly building and zone loads'}[module],
            'dependencies':'.venv_dl_v2' if name in ['cage','polyroom','ultra'] else '.venv_v2',
            'parameter_source':'configs/v2/frozen_protocol.json and per-job configs','result_location':'experiments/v2; results/v2; see experiment_registry.json',
            'experimental_status':'measured results or explicit failed attempts; inspect experiment registry'})
    native='https://github.com/KLEGB/moosas/tree/a933c6f84d421d2efcfe32ec4be6995c33034ffe'
    for n in ['identity','snap','adaptive','regularize']:
        add('m1',n,'V1 adapter' if n=='snap' else 'Direct implementation','local src/fur_v2/m1_geometry',{'identity':'No coordinate modification','snap':'V1 observed slab-coordinate snapping','adaptive':'Median wall-length-dependent tolerance','regularize':'Global length-weighted parallel-plane consensus followed by endpoint constraints'}[n], 'Axis-aligned/near-Manhattan constraints; not a reproduction of a full point-cloud paper' if n=='regularize' else '')
    add('m1','moosas_cleanse','Official module adapter',native,'Official transform interrupted at space-generation callback after cleansing')
    for n in ['none','short_gap','v1_static','v1_milp']:
        add('m2',n,'V1 adapter','src/fur/knowledge.py','V1 recovery with coordinate snapping disabled; M1 handles it separately')
    add('m2','exterior','Direct implementation','observed floor/ceiling footprints','Recover unsupported footprint-outline segments','Cannot infer an entirely unsupported interior wall')
    add('m2','conservative','Direct implementation','observed wall collinearity','Exterior recovery plus short collinear gaps','Interior prior limited to facing existing endpoints')
    add('m2','gestalt','Mechanism-inspired adaptation','https://doi.org/10.1080/17538947.2025.2545582','Closure/proximity: outline completion and orphan endpoint extension','Abstract/metadata verified; full publisher text inaccessible. Not full paper reproduction.')
    add('m2','kinetic','Mechanism adaptation','https://doi.org/10.1109/JSTARS.2025.3615609','Ordered wall extension events plus support/degree graph pruning','KELSE full text checked. Uses B-rep evidence, not scanner semantic segmentation, original point support or the original full optimization.')
    add('m2','factor_graph','Direct constraint adaptation','https://arxiv.org/abs/2404.00385','Damped min-sum inference on binary wall variables and high-order closure factors','Joint M2/M5 mechanism; not the paper learned FGNN or its trained layout generator')
    for n in ['ccr','ccr_raw','btg','vfg']:add('m3',n,'Official module adapter',native,'Official space generation and assembly; topology evaluated separately','Current upstream snapshot differs from historical paper archive')
    for n,mechanism in [('polygonize','Closed cycles of noded observed walls'),('cell','Planar arrangement and graph merging across unsupported boundaries'),('watershed','Occupancy distance-transform markers and watershed regions')]:
        add('m3',n,'Direct implementation','Shapely / SciPy / scikit-image',mechanism,'B-rep adaptation; not a complete reproduction of any cited scan/semantic segmentation pipeline')
    add('m3','cage','Official pretrained inference adapter','https://github.com/ee-Liu/CAGE','Official ResNet50 weights, edge decoder and published polygon postprocessing','Synthetic surface density domain shift. Complete active model tensors loaded; unused checkpoint linesegs_embed head recorded. Upstream PyTorch attention reference used on CUDA.')
    add('m3','polyroom','Official pretrained inference adapter','https://github.com/3dv-casia/PolyRoom','Supplied Mask2Former initialization, uniform query sampling and PolyRoom pretrained refinement','Official input helper CPU/CUDA mismatch fixed in isolated copy. This uses the supplied Mask2Former weights, while README also describes a Mask R-CNN option.')
    add('m4','v1','V1 adapter','src/fur/topology.py','Exact polygon intersection and height overlap')
    add('m4','projection','Direct implementation','src/fur/simulation.py make_surfaces','Split explicit patches at adjacent space intersections and pair matching sides')
    add('m4','grc','Direct implementation','https://doi.org/10.1016/j.autcon.2025.106081','STRtree screening and tolerant plan/height relation classification','Conceptual inspiration only; not the original IFC/CAD GRC implementation. Explicit patch geometry is shared with projection builder.')
    add('m4','native','Official output adapter',native,'Extract shared native elements, owning spaces and geometry from official TTL','Native relations retained; explicit BEM patches use common geometric builder and are separately labeled')
    add('m5','shacl','Standard engine / direct shapes','https://www.w3.org/TR/shacl/','pySHACL type/cardinality constraints, paired geometry and retained-assignment consistency','Retained M4 assignment consistency is not independent missing-link inference. Geometry-only relation checking is reported separately.')
    add('m5','shacl_repair','Direct implementation','src/fur_v2/m5_knowledge','Rebuild constraints and missing relations from retained geometric evidence','No learned feedback; cannot invent lost walls or rooms without evidence')
    add('m5','ultra','Official pretrained inference','https://github.com/DeepGraphLearning/ULTRA','ultra_3g zero-shot typed-tail ranking; original message passing','No fine-tuning, numeric geometry or hidden/inverse target edges. Building-disjoint evaluation; domain transfer may be poor.')
    add('m5','geometric_relations','Direct implementation','scripts/v2/knowledge_baselines.py','Host plane/overlap/orientation, storey elevation and adjacent polygon geometry','Reference-space conditional upper bound in isolated KG experiment; not graph-only inference')
    add('m6','direct','V1 adapter','src/fur/simulation.py','Uniform thermal export from spaces and observed glazing')
    add('m6','kg','Direct implementation','src/fur_v2/m6_transformation','Final IDF consumes KG boundary vertices, bounds, pairedWith and hostedBy','V1 thermal template reused; all its geometric surfaces are discarded before authoritative KG geometry is inserted')
    add('m6','native','Official implementation',native,'Official TTL roundtrip and native IDF export in isolated process','Current snapshot exports EnergyPlus 26.1; raw native operating assumptions differ from uniform 23.1 comparison')
    add('m6','legacy_native','Archived official implementation','https://doi.org/10.24433/CO.2302305.v2','Paper-package CCR/BTG, native TTL reload and native 23.1 IDF','Only Linux path and local engine path compatibility adapted; original archived source preserved')
    add('m6','ifc_bim2sim','Interchange / prerequisite probe','https://github.com/BIM2SIM/bim2sim','IFC4 spaces and corresponding second-level boundary surfaces validated with IfcOpenShell','PythonOCC unavailable; materials, operational data and window opening IFC objects not completed. No bim2sim energy result claimed.','partial')
    add('m7','energyplus','Official engine / V2 output adapter','https://github.com/NREL/EnergyPlus/releases/tag/v23.1.0','Actual annual 8760-hour simulations; exact IDF/weather/engine cache; building and zone SQL outputs','Hourly peaks are hourly mean thermal loads. Overlap crosswalk is accounting, not re-simulation of divided zones.')
    brief=(ROOT/'references/v2/RESEARCH_BRIEF_V2.md').read_text(encoding='utf-8-sig')
    doi=load(ROOT/'references/v2/source_doi_audit.json');papers=[]
    implemented={'10.1109/JSTARS.2025.3615609':'kinetic adaptation','10.1080/17538947.2025.2545582':'Gestalt-inspired adaptation','10.1016/j.autcon.2024.105293':'SHACL concept / own shapes','10.1016/j.autcon.2025.106081':'independent spatial relation checking','10.1016/j.autcon.2025.106427':'bim2sim compatibility probe','10.24433/CO.2302305.v2':'archived code execution','10.26868/25222708.2025.1299':'MOOSAS existing framework'}
    verified={'10.1016/j.autcon.2025.106081':('BIM-based semantic enrichment and knowledge graph generation via geometric relation checking','https://www.sciencedirect.com/science/article/pii/S0926580525001219'),
        '10.1016/j.autcon.2025.106427':('Open-source framework for automated generation of building energy performance simulation models and beyond from BIM Data','https://www.sciencedirect.com/science/article/pii/S0926580525004674'),
        '10.13203/j.whugis20240384':('Extraction of Line Segments from Indoor Point Clouds under Building Geometric Regularization Constraints','https://ch.whu.edu.cn/article/doi/10.13203/j.whugis20240384')}
    for r in doi:
        title=r.get('title',['']);title=title[0] if isinstance(title,list) else title
        verification=r['status'];url='https://doi.org/'+r['doi']
        if r['doi'] in verified:title,url=verified[r['doi']];verification='publisher page verified after Crossref lookup failure'
        if r['doi']=='10.24433/CO.2302305.v2':verification='V1 downloaded paper archive reused; not a Crossref journal article'
        papers.append({'doi':r['doi'],'title':title,'url':url,'verification':verification,'v2_usage':implemented.get(r['doi'],'literature candidate; no dedicated reproduction in this release'),
                       'status':'adapted / probed' if r['doi'] in implemented else 'deferred or background reference','reason':None if r['doi'] in implemented else 'P0 scope prioritizes runnable B-rep methods, CAGE/PolyRoom and ULTRA; specialized scan semantics, training or further physical scenarios remain future work'})
    extras=[('CAGE','https://github.com/ee-Liu/CAGE','official pretrained inference'),('PolyRoom','https://github.com/3dv-casia/PolyRoom','official pretrained inference'),('ULTRA','https://github.com/DeepGraphLearning/ULTRA','official pretrained inference'),('Constrained Layout Generation with Factor Graphs','https://arxiv.org/abs/2404.00385','binary constraint mechanism adapted; not learned FGNN'),('RulE','https://github.com/XiaojuanTang/RuLE','deferred: rule mining / joint rule embedding training not implemented'),('VectorFloorSeg','https://openaccess.thecvf.com/content/CVPR2023/html/Yang_VectorFloorSeg_Two-Stream_Graph_Attention_Network_for_Vectorized_Roughcast_Floorplan_Segmentation_CVPR_2023_paper.html','deferred: dedicated two-stream training and semantic inputs'),('SimpliCity','https://arxiv.org/abs/2404.08104','deferred: building exterior partition model differs from interior B-rep experiment'),('CGAL Shape Regularization','https://doc.cgal.org/latest/Shape_regularization/index.html','deferred: own weighted plane consensus used; no CGAL claim'),('Measuring Impact: Evaluating Thermal Zoning Simplification','https://www.pnnl.gov/publications/measuring-impact-evaluating-thermal-zoning-simplification-energy-efficiency-measures','background for zone-level evaluation; no reproduction of its efficiency-measure study')]
    papers += [{'title':t,'url':u,'v2_usage':usage,'status':'implemented/adapted' if 'inference' in usage or 'adapted;' in usage else 'deferred/background'} for t,u,usage in extras]
    dump(ROOT/'references/v2/method_registry.json',{'methods':methods,'literature_candidates':papers,'official_versions':load(ROOT/'references/v2/upstream_versions.json'),
        'scope_note':'An implemented conceptual adaptation does not claim the source paper full algorithm, training, dataset or reported performance.'})
    print('methods',len(methods),'literature_candidates',len(papers))

if __name__=='__main__':main()
