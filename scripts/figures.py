"""Publication-style figures generated exclusively from recorded V1 artifacts."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib.patches import Polygon as PatchPolygon, FancyBboxPatch, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import networkx as nx
from scipy.stats import spearmanr
from shapely.geometry import shape
from fur.io import *
from fur.topology import knowledge_graph

FIG=ROOT/"figures/v1"
DATA=FIG/"plot_data"
FIG.mkdir(parents=True,exist_ok=True)
DATA.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.titlesize":11,"axes.labelsize":9,
                    "figure.dpi":120,"savefig.dpi":320,"pdf.fonttype":42,"ps.fonttype":42,
                    "axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False,
                    "axes.axisbelow":True,"grid.alpha":.22})
COLORS={"CCR-Raw":"#8b929b","CCR-Full":"#315c94","Geometry":"#db9238","Knowledge-Static":"#9766a7",
        "Ours-V1":"#188575","Ours-NoHost":"#70ac96","BTG":"#b75155","VFG":"#876a4a","Ground-Truth":"#202c3a"}
MAIN=["CCR-Raw","CCR-Full","Geometry","Ours-V1"]
NAMES={"gaps":"Boundary gaps","missing":"Missing surfaces","displacement":"Displacement"}
CAPTIONS={}

def save(fig,number,slug,caption,data=None):
    name=f"fig{number:02d}_{slug}"
    fig.savefig(FIG/(name+".png"),bbox_inches="tight",facecolor="white")
    fig.savefig(FIG/(name+".pdf"),bbox_inches="tight",facecolor="white")
    fig.savefig(FIG/(name+".svg"),bbox_inches="tight",facecolor="white")
    if isinstance(data,pd.DataFrame):
        data.to_csv(DATA/(name+".csv"),index=False)
    elif data is not None:
        dump(DATA/(name+".json"),data)
    CAPTIONS[name]=caption
    plt.close(fig)

def geometry_plan(ax,faces,z=None,color="#5c6f83",alpha=1,linewidth=1.0):
    walls=[f for f in faces if f["category"]==0 and vertical(f)]
    if z is None:
        z=min(np.array(f["vertices"])[:,2].min() for f in walls)
    for f in walls:
        v=np.array(f["vertices"])
        if v[:,2].min()-.01<=z<v[:,2].max()-.01:
            line=wall_line(f)
            x,y=line.xy
            ax.plot(x,y,color=color,alpha=alpha,lw=linewidth)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    return z

def spaces_plan(ax,spaces,z=None,matching=None,reference_ids=None):
    if not spaces:
        ax.text(.5,.5,"No valid spaces",ha="center",va="center",transform=ax.transAxes)
        return
    z=min(s["z0"] for s in spaces) if z is None else z
    cmap=plt.get_cmap("tab20")
    ids=reference_ids if reference_ids is not None else sorted(set((matching or {}).values())) if matching else sorted(s["id"] for s in spaces)
    for s in spaces:
        if abs(s["z0"]-z)>.03:
            continue
        p=shape(s["polygon"])
        label=(matching or {}).get(s["id"],s["id"])
        idx=ids.index(label) if label in ids else len(ids)
        color=cmap(idx%20) if matching is None or s["id"] in matching else "#d8d8d8"
        ax.add_patch(PatchPolygon(np.asarray(p.exterior.coords),facecolor=color,edgecolor="#435160",alpha=.65,lw=.8))
        for hole in p.interiors:
            ax.add_patch(PatchPolygon(np.asarray(hole.coords),facecolor="white",edgecolor="#435160",lw=.6))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")

def geometry3d(ax,faces):
    opaque=[np.asarray(f["vertices"]) for f in faces if f["category"]==0]
    glass=[np.asarray(f["vertices"]) for f in faces if f["category"]==1]
    ax.add_collection3d(Poly3DCollection(opaque,facecolors="#84a2ba",edgecolors="#3a5569",linewidths=.25,alpha=.13))
    if glass:
        ax.add_collection3d(Poly3DCollection(glass,facecolors="#31a3ad",edgecolors="none",alpha=.35))
    allpoints=np.concatenate(opaque)
    lo,hi=allpoints.min(axis=0),allpoints.max(axis=0)
    ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1]);ax.set_zlim(lo[2],hi[2])
    ax.set_box_aspect(np.maximum(hi-lo,1))
    ax.view_init(24,-55)
    ax.set_xlabel("x (m)",labelpad=0);ax.set_ylabel("y (m)",labelpad=0);ax.set_zlabel("z (m)",labelpad=0)
    ax.tick_params(labelsize=7,pad=0)
    for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:
        axis.set_major_locator(MaxNLocator(3))

def common_plan_bounds(axes,spaces,z):
    polys=[shape(s["polygon"]) for s in spaces if abs(s["z0"]-z)<.03]
    bounds=np.array([p.bounds for p in polys])
    x0,y0=bounds[:,:2].min(axis=0);x1,y1=bounds[:,2:].max(axis=0)
    pad=max(x1-x0,y1-y0)*.045
    for ax in axes:
        ax.set_xlim(x0-pad,x1+pad);ax.set_ylim(y0-pad,y1+pad)

def spatial_graph(ax,prediction):
    graph=nx.Graph()
    pos={}
    for s in prediction["spaces"]:
        c=shape(s["polygon"]).centroid
        pos[s["id"]]=(c.x+s["z0"]*.35,c.y+s["z0"]*2.8)
        graph.add_node(s["id"],z=s["z0"])
    graph.add_edges_from((e["source"],e["target"]) for e in prediction["adjacency"])
    if graph:
        nx.draw_networkx_edges(graph,pos,ax=ax,width=.8,edge_color="#a7b5c1")
        nx.draw_networkx_nodes(graph,pos,ax=ax,node_size=42,node_color=[graph.nodes[n]["z"] for n in graph],cmap="viridis")
    ax.set_axis_off()

def example_figures(manifest):
    selected=sorted([c for c in manifest if c["core"] and c["split"]=="test"],key=lambda c:c["case_id"])
    c=selected[0]
    case=c["case_id"]
    variant="missing_exterior_L3_S31"
    base=ROOT/"experiments/v1"/case/variant
    original=read_geo(ROOT/c["clean_path"])
    observed=read_geo(ROOT/"data/corrupted"/case/variant/"observed.geo")
    truth=load(ROOT/c["truth_path"])
    predictions={m:load(base/m/"prediction.json") for m in MAIN}
    repair=load(base/"Ours-V1/repair.json")
    evidence={"case_id":case,"variant":variant,"selection":"lexicographically first core test building, independent of outcome",
              "clean":c["clean_path"],"truth":c["truth_path"],"experiment":str(base.relative_to(ROOT))}
    dump(DATA/"representative_case.json",evidence)
    # 1: workflow, with an explicit reference-only evaluation path.
    fig,ax=plt.subplots(figsize=(12,4))
    ax.set(xlim=(0,12.3),ylim=(0,4));ax.axis("off")
    boxes=[(0.1,2.4,"Observed 3D geometry\nopaque + transparent faces"),(2.6,2.4,"Geometry evidence\nplanes, edges, windows"),
           (5.1,2.4,"Repair candidates\nengineering support"),(7.6,2.4,"Joint selection\nbinary closure optimization"),
           (10.1,2.4,"MOOSAS CCR\nspaces + 1LSB / 2LSB"),(7.6,.5,"BOT-aligned graph\ngeometry + provenance"),
           (10.1,.5,"EnergyPlus 23.1\nhourly thermal loads"),(0.1,.5,"Author reference IDF\nindependent truth"),(3.8,.5,"Evaluation only\nspace / topology / energy")]
    for x,y,label in boxes:
        width=2.0 if x!=3.8 else 2.5
        ax.add_patch(FancyBboxPatch((x,y),width,1,boxstyle="round,pad=.08",facecolor="#e9f3f0" if x==7.6 and y==2.4 else "#edf2f7",edgecolor="#8ca5b8"))
        ax.text(x+width/2,y+.5,label,ha="center",va="center",fontsize=8.5)
    for a,b in [((2.15,2.9),(2.5,2.9)),((4.65,2.9),(5,2.9)),((7.15,2.9),(7.5,2.9)),((9.65,2.9),(10,2.9)),
                ((11.1,2.3),(11.1,1.6)),((10,1),(9.7,1)),((2.2,1),(3.7,1)),((7.5,1),(6.4,1))]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=12,color="#466078"))
    ax.text(6,3.8,"Engineering knowledge-constrained DM–BIM–BEM workflow",ha="center",fontsize=13,weight="bold")
    save(fig,1,"framework","Inference reads observed geometry only; reference information is isolated in evaluation.",evidence)
    # 2: actual input geometry across complexity levels.
    ordered=sorted(selected,key=lambda x:x["zones_idf"])
    sample=[ordered[0],ordered[len(ordered)//2],ordered[-1]]
    fig=plt.figure(figsize=(12,3.7))
    for i,row in enumerate(sample):
        ax=fig.add_subplot(1,3,i+1,projection="3d")
        geometry3d(ax,read_geo(ROOT/row["clean_path"]))
        ax.set_title(f"{row['zones_idf']} reference spaces\n{row['case_id']}",fontsize=10)
    save(fig,2,"dataset_examples","Three actual public parametric buildings, selected by space count.",sample)
    # 3: zoomed defects, same selected surface across severity within each defect.
    fig,axes=plt.subplots(3,3,figsize=(10,9),layout="constrained")
    source_data=[]
    for i,defect in enumerate(["gaps","missing","displacement"]):
        for j,level in enumerate([1,2,3]):
            folder=ROOT/"data/corrupted"/case/f"{defect}_exterior_L{level}_S31"
            labels=load(folder/"corruption.json")
            face=labels["events"][0]
            coords=np.array(face["before"])
            z=float(coords[:,2].min())
            geometry_plan(axes[i,j],original,z,color="#bfc6cf",linewidth=2)
            geometry_plan(axes[i,j],read_geo(folder/"observed.geo"),z,color="#b84d4d",linewidth=1.2)
            lo,hi=coords[:,:2].min(axis=0),coords[:,:2].max(axis=0)
            if defect=="gaps":
                center=coords[0,:2]
                pad=.85
                axes[i,j].set_xlim(center[0]-pad,center[0]+pad);axes[i,j].set_ylim(center[1]-pad,center[1]+pad)
            elif defect=="displacement":
                center=(lo+hi)/2
                pad=1.0
                axes[i,j].set_xlim(center[0]-pad,center[0]+pad);axes[i,j].set_ylim(center[1]-pad,center[1]+pad)
            else:
                common_plan_bounds([axes[i,j]],truth["spaces"],z)
            detail=f"{labels['offset_m']:.2f} m" if defect!="missing" else f"{labels['affected']}/{labels['eligible']} walls"
            axes[i,j].set_title(f"{NAMES[defect]} · {detail}")
            axes[i,j].xaxis.set_major_locator(MaxNLocator(3));axes[i,j].yaxis.set_major_locator(MaxNLocator(3))
            source_data.append({"defect":defect,"severity":level,"record":str((folder/"corruption.json").relative_to(ROOT))})
    save(fig,3,"controlled_defects","Grey: original geometry. Red: observed geometry after deterministic corruption; zooms use logged affected surfaces.",source_data)
    # 4: observed evidence and the original generated spaces.
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout="constrained")
    z=geometry_plan(axes[0],observed)
    axes[0].set_title("Observed wall evidence")
    geometry_plan(axes[1],observed,z,color="#c0c7cf")
    for candidate in repair["candidates"]:
        if abs(candidate["z0"]-z)<.03:
            points=np.array([candidate["a"],candidate["b"]])
            axes[1].plot(points[:,0],points[:,1],color="#db9238" if candidate["eligible"] else "#c5c5c5",ls="--",lw=1)
    axes[1].set_title("Supported repair candidates")
    spaces_plan(axes[2],predictions["CCR-Full"]["spaces"],z)
    axes[2].set_title("Initial CCR spaces")
    common_plan_bounds(axes,truth["spaces"],z)
    save(fig,4,"evidence_and_initial_spaces","Observed geometry, candidate support audit, and the initial full-CCR reconstruction at the lowest storey.",{**evidence,"repair":repair})
    # 5: engineering knowledge hierarchy and actual adjacency.
    kg=knowledge_graph(truth["spaces"],truth["adjacency"])
    graph=nx.Graph()
    graph.add_nodes_from((n["id"],{"type":n["type"]}) for n in kg["nodes"])
    graph.add_edges_from((e["source"],e["target"]) for e in kg["edges"])
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout="constrained")
    positions=nx.spring_layout(graph,seed=31,iterations=150)
    types={"Building":"#315c94","Storey":"#db9238","Space":"#188575","SharedBoundary":"#b8c1cb"}
    nx.draw_networkx_edges(graph,positions,ax=axes[0],alpha=.3,width=.5)
    for typ,color in types.items():
        nodes=[n for n in graph if graph.nodes[n]["type"]==typ]
        nx.draw_networkx_nodes(graph,positions,nodelist=nodes,node_color=color,node_size=45 if typ!="SharedBoundary" else 15,ax=axes[0],label=typ)
    axes[0].set_axis_off();axes[0].legend(loc="upper left",fontsize=8)
    axes[0].set_title("Building–storey–space–interface graph")
    spatial_graph(axes[1],truth);axes[1].set_title("Reference spatial adjacency\ncolour = storey elevation")
    save(fig,5,"engineering_knowledge_graph","BOT-aligned spatial subgraph; geometric element and aperture information is also retained in MOOSAS RDF and repair evidence.",kg)
    # 6: actual optimization selections and constraint completion.
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout="constrained")
    geometry_plan(axes[0],observed,z);axes[0].set_title("Before repair")
    geometry_plan(axes[1],observed,z,color="#aeb9c4")
    for j in repair["selected"]:
        cc=repair["candidates"][j]
        if abs(cc["z0"]-z)<.03:
            points=np.array([cc["a"],cc["b"]]);axes[1].plot(points[:,0],points[:,1],color=COLORS["Ours-V1"],lw=2)
    axes[1].set_title("Selected boundary completion")
    common_plan_bounds(axes[:2],truth["spaces"],z)
    axes[2].bar(["Candidates","Supported","Selected"],[len(repair["candidates"]),sum(c["eligible"] for c in repair["candidates"]),len(repair["selected"])],color=["#bac5cf","#db9238",COLORS["Ours-V1"]])
    axes[2].tick_params(axis="x",rotation=20);axes[2].set_ylabel("Count, all storeys")
    axes[2].set_title(f"Closure completion: {repair['closure_fraction']:.1%}")
    save(fig,6,"constraint_optimization","Candidate support and binary optimization audit for the fixed representative test case.",repair)
    # 7: geometry-to-model chain from recorded artifacts.
    fig=plt.figure(figsize=(12,3.5))
    ax=fig.add_subplot(1,3,1,projection="3d");geometry3d(ax,observed);ax.set_title("DM · observed 3D faces")
    ax=fig.add_subplot(1,3,2);spaces_plan(ax,predictions["Ours-V1"]["spaces"],z);ax.set_title("BIM · recovered spaces")
    ax=fig.add_subplot(1,3,3);spatial_graph(ax,predictions["Ours-V1"]);ax.set_title("BEM topology · paired interfaces")
    fig.tight_layout()
    save(fig,7,"dm_bim_bem_example","Recorded DM input, inferred spaces, and the shared-boundary network used by the EnergyPlus exporter.",evidence)
    # 8: comparable spatial plans, fixed truth-based colouring after matching.
    fig,axes=plt.subplots(1,5,figsize=(15,3.7),layout="constrained")
    spaces_plan(axes[0],truth["spaces"],z);axes[0].set_title("Reference")
    for ax,method in zip(axes[1:],MAIN):
        matches={r["prediction"]:r["reference"] for r in load(base/method/"matching.json")}
        spaces_plan(ax,predictions[method]["spaces"],z,matching=matches,reference_ids=sorted(s["id"] for s in truth["spaces"]))
        metric=load(base/method/"metrics.json")
        ax.set_title(f"{method}\nF1 = {metric['space_f1']:.3f}")
    common_plan_bounds(axes,truth["spaces"],z)
    save(fig,8,"space_reconstruction_comparison","Fixed representative case. Unmatched predicted spaces are grey; scores are computed over all storeys.",evidence)
    # 9: topology, including vertical adjacency.
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout="constrained")
    for ax,label,pred in zip(axes,["Reference","CCR-Full","Ours-V1"],[truth,predictions["CCR-Full"],predictions["Ours-V1"]]):
        spatial_graph(ax,pred);ax.set_title(f"{label}\n{len(pred['spaces'])} nodes / {len(pred['adjacency'])} edges")
    save(fig,9,"topology_reconstruction","Spatial adjacency graphs from actual reference and reconstructed spaces; positions are geometric centroids with an elevation offset.",evidence)

def results_figures(df):
    test=df[(df.split=="test") & (df.defect!="clean")]
    percase=test.groupby(["method","case_id"])[["space_f1","adjacency_f1","aligned_graph_similarity","shared_2lsb_area_f1","area_relative_error","conversion_success"]].mean().reset_index()
    # 10: recovered spatial-knowledge graph, no claim of full ontology accuracy.
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    for ax,metric,title in zip(axes,["aligned_graph_similarity","shared_2lsb_area_f1"],["Aligned spatial graph similarity","Shared 2LSB area F1"]):
        for i,method in enumerate(MAIN):
            values=percase[percase.method==method][metric]
            ax.scatter(np.full(len(values),i)+np.linspace(-.12,.12,len(values)),values,color=COLORS[method],alpha=.6,s=20)
            ax.plot([i-.25,i+.25],[values.mean()]*2,color=COLORS[method],lw=3)
        ax.set_xticks(range(len(MAIN)),MAIN,rotation=20);ax.set_ylim(-.02,1.04);ax.set_title(title);ax.grid(axis="y")
    save(fig,10,"spatial_knowledge_recovery","Each dot is one held-out building averaged across its defect conditions; graph matching uses geometry, not source IDs.",percase)
    # 11: overall comparison with building-bootstrap intervals.
    ci=pd.read_csv(ROOT/"results/v1/bootstrap_building_ci.csv")
    fig,axes=plt.subplots(1,3,figsize=(11,3.6),layout="constrained")
    for ax,metric,title in zip(axes,["space_f1","adjacency_f1","conversion_success"],["Space F1","Adjacency F1","Non-empty space output"]):
        sub=ci[ci.metric==metric].set_index("method").loc[MAIN]
        means=sub["mean"].to_numpy()
        errors=np.array([means-sub.ci_low.to_numpy(),sub.ci_high.to_numpy()-means])
        ax.bar(MAIN,means,color=[COLORS[m] for m in MAIN],yerr=errors,capsize=3)
        ax.set_ylim(0,1.1);ax.set_title(title);ax.tick_params(axis="x",rotation=25);ax.grid(axis="y")
    save(fig,11,"overall_performance","Held-out defect experiments; 95% intervals from 2,000 building-level bootstrap draws. Failures remain in conversion and reconstruction denominators.",ci)
    # 12: defect type comparisons.
    data=test.groupby(["method","defect","case_id"])[["space_f1","adjacency_f1"]].mean().reset_index()
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    types=["gaps","missing","displacement"]
    for ax,metric in zip(axes,["space_f1","adjacency_f1"]):
        for i,method in enumerate(MAIN):
            values=[data[(data.method==method)&(data.defect==d)][metric].mean() for d in types]
            ax.bar(np.arange(3)+(i-1.5)*.18,values,width=.17,label=method,color=COLORS[method])
        ax.set_xticks(range(3),[NAMES[d] for d in types]);ax.set_ylim(0,1.08);ax.set_ylabel(metric.replace("_"," "));ax.grid(axis="y")
    axes[1].legend(ncol=2,loc="lower left")
    save(fig,12,"defect_types","Building-macro comparison for each defect family, averaging severity and location within buildings.",data)
    # 13: severity response.
    data=test.groupby(["method","defect","severity","case_id"])["space_f1"].mean().reset_index()
    fig,axes=plt.subplots(1,3,figsize=(12,3.6),layout="constrained")
    for ax,defect in zip(axes,types):
        for method in MAIN:
            sub=data[(data.method==method)&(data.defect==defect)].groupby("severity").space_f1.mean()
            ax.plot(sub.index,sub.values,"o-",label=method,color=COLORS[method],lw=1.6,ms=4)
        ax.set_xticks([1,2,3]);ax.set_ylim(0,1.03);ax.set_xlabel("Severity level");ax.set_title(NAMES[defect]);ax.grid()
    axes[0].set_ylabel("Space F1");axes[-1].legend(fontsize=8)
    save(fig,13,"robustness_curves","Gaps/displacements: 0.10, 0.30, 0.60 m on 20% of eligible walls. Missing surfaces: 5%, 15%, 30% of eligible walls.",data)
    # 14: ablations.
    methods=["CCR-Full","Geometry","Knowledge-Static","Ours-NoHost","Ours-V1"]
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    for ax,metric in zip(axes,["space_f1","aligned_graph_similarity"]):
        values=percase.groupby("method")[metric].mean().reindex(methods)
        ax.bar(range(len(methods)),values,color=[COLORS[m] for m in methods]);ax.set_xticks(range(len(methods)),methods,rotation=28)
        ax.set_ylim(0,1.06);ax.set_ylabel(metric.replace("_"," "));ax.grid(axis="y")
    save(fig,14,"module_ablation","Geometry: snapping and short-gap repair. Static: independently accepted supported candidates. NoHost: zero window-host reward in the joint objective.",percase)
    # 19: recorded runtime and peak RSS, clean-input runs.
    clean=df[df.variant=="clean"]
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    for method in ["CCR-Raw","CCR-Full","VFG","Ours-V1"]:
        sub=clean[(clean.method==method)&clean.conversion_success.astype(bool)]
        axes[0].scatter(sub.reference_spaces,sub.pipeline_seconds,s=23,alpha=.65,label=method,color=COLORS[method])
        axes[1].scatter(sub.input_faces,sub.peak_rss_mb,s=23,alpha=.65,label=method,color=COLORS[method])
    axes[0].set(xlabel="Reference spaces",ylabel="Pipeline wall time (s)")
    axes[1].set(xlabel="Input faces",ylabel="Per-process peak RSS (MiB)")
    for ax in axes:ax.grid()
    axes[1].legend(fontsize=8)
    save(fig,19,"runtime_scalability","Observed single-process wall times and peak resident memory on the shared server; this is an empirical scaling plot, not an asymptotic complexity claim.",clean)

def energy_figures(energy):
    valid=energy[(energy.status=="ok") & energy.method.isin(["CCR-Full","Geometry","Ours-V1"])].copy()
    for number,key,title in [(15,"heating_kwh","Annual heating demand"),(16,"cooling_kwh","Annual cooling demand")]:
        fig,ax=plt.subplots(figsize=(5.6,5.0),layout="constrained")
        for method in ["CCR-Full","Geometry","Ours-V1"]:
            sub=valid[valid.method==method]
            ax.scatter(sub["reference_"+key+"_m2"],sub[key+"_m2"],label=method,color=COLORS[method],s=35,alpha=.65,edgecolors="white",linewidth=.3)
        hi=np.nanmax(valid[["reference_"+key+"_m2",key+"_m2"]].to_numpy())*1.05
        ax.plot([0,hi],[0,hi],ls="--",color="#929ca7",lw=1)
        ax.set(xlim=(0,hi),ylim=(0,hi),xlabel="Reference (kWh / reference m²)",ylabel="Prediction (kWh / reference m²)",title=title)
        ax.legend();ax.grid()
        save(fig,number,key.split("_")[0]+"_fidelity","Annual EnergyPlus ideal-load demand, normalized by the same reference floor area. Each point is one completed case/condition/method pair; failed simulations are reported separately.",valid)
    # 17: deterministic representative energy case, monthly and hourly outputs.
    cases=sorted(valid.case_id.unique())
    case=cases[0]
    ref=energy[(energy.case_id==case)&(energy.method=="Ground-Truth")].iloc[0]
    reference=pd.read_csv(ROOT/ref.output/"hourly.csv")
    variant="missing_exterior_L3_S31"
    series={"Ground-Truth":reference}
    sources=[]
    for method in ["CCR-Full","Geometry","Ours-V1"]:
        sub=valid[(valid.case_id==case)&(valid.variant==variant)&(valid.method==method)]
        if len(sub):
            row=sub.iloc[0];series[method]=pd.read_csv(ROOT/row.output/"hourly.csv");sources.append(row.to_dict())
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout="constrained")
    area=ref.reference_area_m2
    for method,frame in series.items():
        month=frame.groupby("Month")[["heating_kwh","cooling_kwh"]].sum()/area
        for j,key in enumerate(["heating_kwh","cooling_kwh"]):
            axes[0,j].plot(month.index,month[key],"o-",ms=3,color=COLORS[method],label=method)
            mask=(frame.Month==(1 if j==0 else 7))&(frame.Day<=7)
            axes[1,j].plot(np.arange(mask.sum()),frame.loc[mask,key]/area,color=COLORS[method],lw=.8,label=method)
    for j,label in enumerate(["Heating","Cooling"]):
        axes[0,j].set(xlabel="Month",ylabel="kWh / reference m²",title=label+" · monthly totals",xticks=range(1,13))
        axes[1,j].set(xlabel="Hour of selected week",ylabel="kWh / reference m²",title=label+(" · first January week" if j==0 else " · first July week"))
    for ax in axes.flat:ax.grid()
    axes[0,1].legend(fontsize=8)
    fig.suptitle(f"Annual and hourly performance · {case}",fontsize=12)
    save(fig,17,"energy_time_series","Fixed lexicographically first simulated test building; severe exterior missing-surface condition. Curves are read from EnergyPlus SQL-derived hourly CSVs.",pd.DataFrame(sources).drop(columns=["thermal_settings"],errors="ignore"))
    # 18: descriptive geometry / energy association, with repeated cases identified in data.
    data=valid.dropna(subset=["space_f1","adjacency_f1","envelope_relative_error","volume_relative_error"]).copy()
    data["space_error"]=1-data.space_f1
    data["topology_error"]=1-data.adjacency_f1
    data["thermal_demand_error"]=(abs(data.heating_kwh_m2-data.reference_heating_kwh_m2)+abs(data.cooling_kwh_m2-data.reference_cooling_kwh_m2))/(data.reference_heating_kwh_m2+data.reference_cooling_kwh_m2)
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout="constrained")
    for ax,x,label in zip(axes.flat,["space_error","topology_error","envelope_relative_error","volume_relative_error"],
                          ["1 − space F1","1 − adjacency F1","Envelope relative error","Volume relative error"]):
        for method in ["CCR-Full","Geometry","Ours-V1"]:
            sub=data[data.method==method];ax.scatter(sub[x],sub.thermal_demand_error,color=COLORS[method],label=method,s=23,alpha=.65)
        rho=spearmanr(data[x],data.thermal_demand_error).statistic if data[x].nunique()>1 else np.nan
        ax.set(xlabel=label,ylabel="Combined thermal-demand error",title=f"Descriptive Spearman ρ = {rho:.2f}");ax.grid()
    axes[0,1].legend(fontsize=8)
    save(fig,18,"geometry_energy_association","Descriptive association on successful paired runs. Repeated conditions from the same building are not independent; no significance claim is made.",data)

def main():
    manifest=load(ROOT/"data/processed/manifest.json")
    df=pd.read_csv(ROOT/"results/v1/case_metrics.csv")
    example_figures(manifest)
    results_figures(df)
    energy=pd.read_csv(ROOT/"results/v1/energy_case_metrics.csv")
    energy_figures(energy)
    dump(FIG/"captions.json",CAPTIONS)
    dump(FIG/"source_manifest.json",{str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/"results/v1/case_metrics.csv",ROOT/"results/v1/energy_case_metrics.csv",ROOT/"results/v1/bootstrap_building_ci.csv"]})
    print("Generated",len(CAPTIONS),"figures in PNG, PDF, SVG",flush=True)

if __name__=="__main__":
    main()
