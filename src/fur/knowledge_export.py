"""Element-level engineering graph export for inspectable representative cases."""
from __future__ import annotations
import json
import numpy as np
from shapely.geometry import shape
from rdflib import Graph, Namespace, Literal, RDF, URIRef
from urllib.parse import quote
from .io import horizontal,vertical,wall_line,plan,dump
from .topology import knowledge_graph

def export_graph(prediction,faces,output,source_geometry):
    kg=knowledge_graph(prediction["spaces"],prediction["adjacency"],{"source_geometry":source_geometry})
    polys={s["id"]:shape(s["polygon"]) for s in prediction["spaces"]}
    walls=[]
    windows=[]
    for i,f in enumerate(faces):
        typ="Window" if f["category"]==1 else "Wall" if vertical(f) else "Slab" if horizontal(f) else "OtherSurface"
        identifier="element_"+str(i)
        v=np.asarray(f["vertices"])
        node={"id":identifier,"type":typ,"vertices":f["vertices"],"source_face":f["id"],
              "inferred":f["id"].startswith("inferred_"),"z_min":float(v[:,2].min()),"z_max":float(v[:,2].max())}
        kg["nodes"].append(node)
        kg["edges"].append({"source":"building","relation":"hasElement","target":identifier})
        if vertical(f):
            line=wall_line(f)
            if typ=="Wall":walls.append((identifier,line,node))
            if typ=="Window":windows.append((identifier,line,node))
        for s in prediction["spaces"]:
            p=polys[s["id"]]
            related=False
            if typ in ["Wall","Window"]:
                dz=min(s["z1"],node["z_max"])-max(s["z0"],node["z_min"])
                related=dz>.05 and p.boundary.intersection(line.buffer(.015,cap_style=2)).length>.10
            elif typ=="Slab":
                related=min(abs(s["z0"]-node["z_min"]),abs(s["z1"]-node["z_min"]))<.025 and p.intersection(plan(f)).area>.05
            if related:
                kg["edges"].append({"source":s["id"],"relation":"adjacentElement","target":identifier})
    unhosted=[]
    for identifier,line,node in windows:
        hosts=[]
        for wid,wline,w in walls:
            dz=min(node["z_max"],w["z_max"])-max(node["z_min"],w["z_min"])
            covered=line.intersection(wline.buffer(.025,cap_style=2)).length/max(line.length,1e-9)
            if dz>=(node["z_max"]-node["z_min"])*.95 and covered>.90:
                hosts.append((covered,wid))
        if hosts:
            kg["edges"].append({"source":max(hosts)[1],"relation":"hasSubElement","target":identifier})
        else:
            unhosted.append(identifier)
    kg["evidence"].update(unhosted_windows=unhosted,entity_scope="Geometry-derived walls, slabs, glazing, spaces, storeys, shared interfaces")
    dump(output.with_suffix(".json"),kg)
    graph=Graph()
    bot=Namespace("https://w3id.org/bot#")
    fur=Namespace("https://example.org/paper-fur/v1#")
    prov=Namespace("http://www.w3.org/ns/prov#")
    graph.bind("bot",bot);graph.bind("fur",fur);graph.bind("prov",prov)
    ids={n["id"]:fur[n["id"]] for n in kg["nodes"]}
    bot_types={"Building":"Building","Storey":"Storey","Space":"Space","SharedBoundary":"Interface"}
    for n in kg["nodes"]:
        subject=ids[n["id"]]
        graph.add((subject,RDF.type,bot[bot_types.get(n["type"],"Element")]))
        graph.add((subject,fur.elementType,Literal(n["type"])))
        if "vertices" in n:
            graph.add((subject,fur.vertices,Literal(json.dumps(n["vertices"]))))
            graph.add((subject,fur.inferred,Literal(n["inferred"])))
            source=URIRef("urn:fur:source:"+quote(source_geometry,safe="")+":"+quote(n["source_face"],safe=""))
            graph.add((source,RDF.type,prov.Entity))
            graph.add((subject,prov.wasDerivedFrom,source))
    for e in kg["edges"]:
        predicate=fur.boundedBy if e["relation"]=="boundedBy" else bot[e["relation"]]
        graph.add((ids[e["source"]],predicate,ids[e["target"]]))
    graph.serialize(output.with_suffix(".ttl"),format="turtle")
    return {"nodes":len(kg["nodes"]),"edges":len(kg["edges"]),"triples":len(graph),"unhosted_windows":len(unhosted)}
