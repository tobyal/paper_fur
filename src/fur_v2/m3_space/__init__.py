import numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union,polygonize
from fur.topology import space_record
from fur_v2.common.geometry import storeys,parts,line_segments

def polygon_spaces(faces,cell=False,wall_threshold=.5):
    output=[];audits=[]
    for level in storeys(faces):
        footprint=level["footprint"];lines=level["lines"]
        if cell:
            diagonal=np.linalg.norm(np.array(footprint.bounds[2:])-np.array(footprint.bounds[:2]))*2
            extended=[]
            for line in lines:
                ends=np.array(line.coords);d=(ends[-1]-ends[0])/line.length;c=ends.mean(axis=0)
                extended+=parts(LineString([c-d*diagonal,c+d*diagonal]).intersection(footprint))
            network=unary_union(extended+line_segments(footprint.boundary))
        else:network=unary_union(lines)
        cells=[p for p in polygonize(network) if p.area>=1 and p.intersection(footprint).area>.95*p.area]
        if cell and cells:
            parent=list(range(len(cells)))
            def root(i):
                while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
                return i
            observed=unary_union(lines).buffer(.02,cap_style=2)
            links=[]
            for i,a in enumerate(cells):
                for j in range(i+1,len(cells)):
                    shared=a.boundary.intersection(cells[j].boundary)
                    if shared.length<.025:continue
                    support=shared.intersection(observed).length/shared.length
                    links.append({"cell_a":i,"cell_b":j,"wall_support":float(support),"length":shared.length})
                    if support<wall_threshold:parent[root(j)]=root(i)
            merged={}
            for i,p in enumerate(cells):merged.setdefault(root(i),[]).append(p)
            final=[p for rows in merged.values() for p in parts(unary_union(rows),"Polygon")]
            audits.append({"z0":level["z0"],"primitive_cells":len(cells),"cell_edges":links,"merged_regions":len(final)})
        else:final=cells
        for p in final:
            output.append(space_record(f"space_{len(output)}",p,level["z0"],level["z1"]))
    return output,{"cell_graphs":audits,"wall_threshold":wall_threshold,"footprint_source":"intersection of observed floor and ceiling unions"}

def watershed_spaces(faces,resolution=256,min_peak_distance_m=2.):
    import cv2
    from scipy.ndimage import distance_transform_edt,label
    from skimage.feature import peak_local_max
    from skimage.segmentation import watershed
    output=[];audit=[]
    for level in storeys(faces):
        p=level["footprint"];xmin,ymin,xmax,ymax=p.bounds
        scale=max(xmax-xmin,ymax-ymin)/(resolution-4)
        origin=np.array([xmin,ymin])-2*scale
        def coords(xy):return np.rint((np.array(xy)-origin)/scale).astype(np.int32)
        mask=np.zeros((resolution,resolution),np.uint8)
        for polygon in parts(p,"Polygon"):
            cv2.fillPoly(mask,[coords(polygon.exterior.coords)],1)
            for hole in polygon.interiors:cv2.fillPoly(mask,[coords(hole.coords)],0)
        free=mask.copy()
        for line in level["lines"]:cv2.polylines(free,[coords(line.coords)],False,0,1)
        distance=distance_transform_edt(free)
        peaks=peak_local_max(distance,min_distance=max(2,int(min_peak_distance_m/scale)),labels=free,exclude_border=False)
        markers=np.zeros_like(free,dtype=np.int32)
        for i,point in enumerate(peaks,1):markers[tuple(point)]=i
        markers,_=label(markers>0)
        labels=watershed(-distance,markers,mask=free)
        for k in range(1,int(labels.max())+1):
            contours,_=cv2.findContours((labels==k).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            for contour in contours:
                pts=contour[:,0,:]*scale+origin
                if len(pts)<3:continue
                geometry=Polygon(pts).buffer(0).intersection(p)
                for poly in parts(geometry,"Polygon"):
                    if poly.area>=1:output.append(space_record(f"space_{len(output)}",poly,level["z0"],level["z1"]))
        audit.append({"z0":level["z0"],"resolution":resolution,"metres_per_pixel":scale,"origin":origin.tolist(),"peaks":len(peaks)})
    return output,{"rasterization":audit,"method":"observed-wall occupancy distance-transform watershed"}

def run(faces,method,params,workdir):
    if method in ["ccr","ccr_raw","btg","vfg"]:
        from .native import reconstruct
        return reconstruct(faces,method,params,workdir)
    if method in ["polygonize","cell"]:return polygon_spaces(faces,method=="cell",**params)
    if method=="watershed":return watershed_spaces(faces,**params)
    if method in ["cage","polyroom"]:
        from .learning import reconstruct
        return reconstruct(faces,method,params,workdir)
    raise KeyError(method)
