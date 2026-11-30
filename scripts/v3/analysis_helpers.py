"""Post-experiment attribution; does not modify inference or frozen selections."""
def no_feedback_choice(trace,candidates,near_tie=.15):
    best=min(h['score'] for h in trace['hypotheses'])
    near=[h for h in trace['hypotheses'] if h['score']<=best+near_tie]
    return min(near,key=lambda h:(sum(candidates[i]['length'] for i in h['selected']),h['score'],h['selected']))['selected']

def feedback_changes(traces,candidates,near_tie=.15):
    changes=[]
    for i,t in enumerate(traces):
        before=no_feedback_choice(t,candidates,near_tie)
        if before!=t['selected']:
            changes.append({'storey':i,'before':before,'first_stage_best':t['provisional_selected'],
                            'after':t['selected'],'feedback':t['feedback']})
    return changes

def engineering_signatures(kg):
    """Compare physical graph content without dependence on regenerated IDs."""
    import hashlib,json
    from shapely.geometry import shape
    types={'Space','Boundary','Window','Opening','ObservedWall','InferredWall','Slab'}
    nodes={n['id']:n for n in kg['nodes'] if n['type'] in types};signatures={}
    def signature(identifier):
        if identifier in signatures:return signatures[identifier]
        n=nodes[identifier]
        if n['type']=='Space':value=[n['type'],round(n['z0'],5),round(n['z1'],5),shape(n['polygon']).normalize().wkb_hex]
        else:
            value=[n['type'],sorted(tuple(round(float(x),5) for x in v) for v in n.get('vertices',[]))]
            if n['type']=='Boundary':value += [n['surface_type'],signature(n['zone'])]
        result=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest();signatures[identifier]=result;return result
    for identifier in nodes:signature(identifier)
    relations={'bounds','pairedWith','hostedBy','hostedByElement','correspondsTo','adjacentZone'}
    edges={(signatures[e['source']],e['relation'],signatures[e['target']],round(float(e['area']),5) if 'area' in e else None) for e in kg['edges'] if e['relation'] in relations and e['source'] in signatures and e['target'] in signatures}
    return signatures,edges
