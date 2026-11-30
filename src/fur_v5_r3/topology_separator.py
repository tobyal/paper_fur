"""A NetworkX computational view linked to RDF, constrained s-t cuts and gap goals."""
import math
import numpy as np
import networkx as nx
from shapely.geometry import shape
from shapely.ops import unary_union
from fur_v3.candidates import line,coverage
from fur_v3.spatial_hypotheses import partition

# Fixed numerical resolution, not a learned objective parameter. Integer flow
# avoids floating residual cuts whose returned partitions violate hard edges.
CAPACITY_SCALE=1_000_000

def discover(arr,candidates,probabilities,graph,prefix,config):
    dual=nx.Graph();dual.add_nodes_from(range(len(arr['cells'])));edge_records=[];seeds=[];anchors=[]
    observed=[shape(e['geometry']) for e in arr['edges'] if e['observed']]
    for i in arr['candidate_ids']:
        c=candidates[i]
        if probabilities[i]>=config['separator_seed_probability']:anchors.append((line(c),i))
    anchors += [(g,None) for g in observed]
    for i,geom in enumerate(arr['cells']):
        name=prefix+f'cell:{i}';graph.node(name,'Entity','Inferred',entityType='AtomicCell');graph.attach(name,geom)
        graph.state(name,'Inferred','cell_rebuild');graph.link(name,'dependsOn',prefix+'cells')
        dual.nodes[i].update(knowledge_id=name,geometry_version=graph.get(name,'geometryVersion'),area=arr['areas'][i])
    for index,e in enumerate(arr['edges']):
        name=prefix+f'edge:{index}';g=shape(e['geometry']);candidate_ids=e['candidate_ids']
        graph.node(name,'TopologicalStructure','Observed' if e['observed'] else 'Unresolved',structureType='CellAdjacency',observedSupport=e['observed']);graph.attach(name,e['geometry'])
        graph.state(name,'Observed' if e['observed'] else 'Unresolved','cell_rebuild');graph.link(name,'dependsOn',prefix+'cells')
        graph.link(name,'separates',prefix+f"cell:{e['a']}");graph.link(name,'separates',prefix+f"cell:{e['b']}")
        for c in candidate_ids:graph.link(name,'correspondsTo',prefix+f'candidate:{c}');graph.link(name,'supportedBy',prefix+f'evidence:{c}')
        if e['observed']:continue # Reliable walls are fixed blocked edges.
        eligible=[c for c in candidate_ids if probabilities[c]>=config['cut_min_probability']]
        proof=None
        if eligible:
            best=max(eligible,key=lambda c:probabilities[c]);capacity=e['length']*(-math.log(max(probabilities[best],1e-9))+.04);proof={'candidate':best}
        else:
            capacity=1e9
            # A virtual gap is queryable only along an observed/supported collinear anchor.
            if not candidate_ids:
                a,b=np.asarray(g.coords)[[0,-1]];direction=(b-a)/max(g.length,1e-9)
                for w,cid in anchors:
                    u,v=np.asarray(w.coords)[[0,-1]];d=(v-u)/max(w.length,1e-9)
                    perpendicular=abs(np.cross(d,a-u))
                    if abs(direction@d)>.999 and perpendicular<.025 and w.distance(g)<config['gap_distance']:
                        capacity=e['length']*config['gap_cost'];proof={'anchor':w.wkt,'candidate':cid,'kind':'supported_geometric_query_only'};break
        units=max(1,int(round(capacity*CAPACITY_SCALE)))
        row={**e,'edge_id':name,'capacity':capacity,'capacity_units':units,'support':proof,'index':index};edge_records.append(row)
        a,b=e['a'],e['b']
        if dual.has_edge(a,b):dual[a][b]['capacity']+=units;dual[a][b]['records'].append(row)
        else:dual.add_edge(a,b,capacity=units,records=[row])
        if eligible and max(probabilities[c] for c in eligible)>=config['separator_seed_probability']:seeds.append((a,b,name,max(probabilities[c] for c in eligible)))
    groups=[];gaps=[];seen=set();base_count=len(set(partition(arr,[])['labels']))
    for a,b,seed,confidence in sorted(seeds,key=lambda x:(-x[3],x[2]))[:config['cut_budget']]:
        if not nx.has_path(dual,a,b):continue
        value,(left,right)=nx.minimum_cut(dual,a,b,capacity='capacity')
        cut=[r for u in left for v in dual.neighbors(u) if v in right for r in dual[u][v]['records']]
        assert isinstance(value,int) and sum(r['capacity_units'] for r in cut)==value,'Cut value and partition disagree'
        if value>=100_000_000*CAPACITY_SCALE:continue
        assert all(r['support'] is not None for r in cut),'Unsupported auxiliary edge entered an accepted cut'
        ids=sorted({r['support']['candidate'] for r in cut if r['candidate_ids'] and r['support'] is not None})
        missing=[r for r in cut if not r['candidate_ids']]
        key=(tuple(ids),tuple(r['edge_id'] for r in missing))
        if key in seen or not ids:continue
        seen.add(key);name=prefix+'separator:'+str(len(groups));area=sum(arr['areas'][i] for i in left);total=sum(arr['areas']);importance=min(area,total-area)/max(total,1e-9)*2
        valid=len(set(partition(arr,ids)['labels']))>base_count
        critical=[i for i in ids if len(set(partition(arr,[j for j in ids if j!=i])['labels']))<len(set(partition(arr,ids)['labels']))] if not missing else []
        group={'id':name,'candidate_ids':ids,'missing_edges':[r['edge_id'] for r in missing],'seed':seed,'source_cells':[a,b],'cut_cost':value/CAPACITY_SCALE,'cut_capacity_units':value,'reconstructed_cut_capacity_units':sum(r['capacity_units'] for r in cut),'capacity_scale':CAPACITY_SCALE,'topological_importance':importance,'separates_without_missing':valid,'critical_candidates':critical,'interpretation':'potential separator; open-space alternative remains admissible'}
        groups.append(group);graph.node(name,'TopologicalStructure','Supported' if not missing else 'Unresolved',structureType='SeparatorSet',**group)
        graph.clear_links(name,'consistsOf');graph.clear_links(name,'dependsOn');graph.clear_links(name,'separates')
        graph.state(name,'Supported' if not missing else 'Unresolved','separator_search');graph.link(name,'dependsOn',prefix+'topology')
        for c in ids:graph.link(name,'consistsOf',prefix+f'candidate:{c}');graph.link(name,'dependsOn',prefix+f'assertion:{c}')
        graph.link(name,'separates',prefix+f'cell:{a}');graph.link(name,'separates',prefix+f'cell:{b}')
        for r in missing:
            goal=prefix+'gap:'+str(len(gaps));graph.node(goal,'KnowledgeGoal','Unresolved',targetType='MissingSeparatorConnection',importance=importance,evidence=r['support']);graph.attach(goal,r['geometry']);graph.link(name,'dependsOn',goal)
            graph.state(goal,'Unresolved','separator_search')
            gaps.append({'goal':goal,'separator':name,'geometry':r['geometry'],'candidate_ids':ids,'importance':importance,'evidence':r['support']})
    return dual,{'groups':groups,'gaps':gaps,'edges':edge_records,'cut_queries':min(len(seeds),config['cut_budget']),'nodes':len(dual),'edges_count':len(dual.edges)}

def update_separation(graph,prefix,arr,chosen):
    labels=partition(arr,chosen)['labels']
    for i,e in enumerate(arr['edges']):
        name=prefix+f'edge:{i}';graph.set(name,'separationState','Separated' if labels[e['a']]!=labels[e['b']] else 'Connected')
    return labels
