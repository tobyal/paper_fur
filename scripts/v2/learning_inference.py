#!/usr/bin/env python3
"""Official pretrained forward passes with isolated inference-only import adapters."""
import ast,argparse,json,sys,os,math,hashlib,shutil,time,difflib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]

def parser_from_file(path):
    tree=ast.parse(path.read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='get_args_parser')
    scope={'argparse':argparse,'np':np,'math':math};exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),scope)
    return scope['get_args_parser']().parse_args([])

def prepare_source(name):
    source=ROOT/'third_party/v2'/name;target=ROOT/'third_party/v2/inference_adapters'/name;target.mkdir(parents=True,exist_ok=True);patches=[]
    for folder in ['models','util']:
        for file in (source/folder).rglob('*.py'):
            if any(s in file.parts for s in ['build','dist','__pycache__']):continue
            relative=file.relative_to(source);dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True);old=file.read_text();new=old
            if relative.as_posix() in ['models/roomformer.py','models/dn_components.py']:
                lines=new.splitlines(keepends=True);tree=ast.parse(new)
                for node in reversed(tree.body):
                    if isinstance(node,ast.ImportFrom) and node.module in ['losses','models.losses','datasets','matcher']:
                        del lines[node.lineno-1:node.end_lineno]
                new=''.join(lines)
            if str(relative).endswith('backbone.py'):new=new.replace('pretrained=True','pretrained=False').replace('pretrained=is_main_process()','pretrained=False')
            if name=='PolyRoom' and relative.as_posix()=='util/poly_ops.py':
                # Published helper mixes CPU vertices with CUDA interpolation
                # tensors. Align devices without changing sampled coordinates.
                new=new.replace('torch.tensor(vertices[0], dtype = torch.float32)','torch.tensor(vertices[0], dtype = torch.float32).cuda()')
                new=new.replace('torch.tensor(vertices[j])','torch.tensor(vertices[j]).cuda()')
            if str(relative).endswith('ms_deform_attn_func.py'):
                new=new.replace('import MultiScaleDeformableAttention as MSDA','MSDA = None  # inference uses the upstream PyTorch reference operator')
                oldcall='output = MSDA.ms_deform_attn_forward(\n            value, value_spatial_shapes, value_level_start_index, sampling_locations, attention_weights, ctx.im2col_step)'
                if oldcall not in new:raise ValueError('Unexpected upstream attention source')
                new=new.replace(oldcall,'output = ms_deform_attn_core_pytorch(value, value_spatial_shapes, sampling_locations, attention_weights)')
            if not dest.exists() or dest.read_text()!=new:dest.write_text(new)
            if new!=old:patches.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=str(relative),tofile=str(relative)))
    patch=target/'adaptation.patch';patch_text=''.join(patches)
    if not patch.exists() or patch.read_text()!=patch_text:patch.write_text(patch_text)
    return target

def extracted_function(path,name,scope):
    node=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),scope);return scope[name]

def mask_initializer(folder):
    import importlib.util
    from mmdet.apis import init_detector,inference_detector
    from mmengine import Config
    spec=importlib.util.spec_from_file_location('mmdet.datasets.str3dcoco',ROOT/'third_party/v2/PolyRoom/str3dcoco.py')
    dataset_module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=dataset_module;spec.loader.exec_module(dataset_module)
    config=Config.fromfile(folder/'mask2former_config.py')
    # Inference needs no training dataset; the official supplied Mask2Former
    # checkpoint supplies every pretrained backbone weight.
    def clear_pretrain(node):
        if isinstance(node,dict):
            if node.get('init_cfg',{} ) and isinstance(node.get('init_cfg'),dict) and node['init_cfg'].get('type')=='Pretrained':node['init_cfg']=None
            for v in node.values():clear_pretrain(v)
        elif isinstance(node,list):
            for v in node:clear_pretrain(v)
    clear_pretrain(config.model)
    detector=init_detector(config,str(folder/'Mask2former.pth'),device='cuda:0')
    return detector,inference_detector

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--method',required=True);parser.add_argument('--manifest',required=True);parser.add_argument('--output',required=True);a=parser.parse_args()
    import torch,cv2
    torch.set_num_threads(1);torch.manual_seed(31);torch.cuda.manual_seed_all(31)
    name={'cage':'CAGE','polyroom':'PolyRoom'}[a.method];source=ROOT/'third_party/v2'/name;adapter=prepare_source(name);sys.path.insert(0,str(adapter))
    args=parser_from_file(source/'eval.py');args.backbone='resnet50';args.device='cuda'
    from models import build_model
    model=build_model(args,train=False).cuda().eval()
    folder=ROOT/'third_party/v2/weights'/name
    if a.method=='cage':checkpoint=folder/'CAGE_stru3d_resnet50.pth'
    else:
        candidates=[p for p in folder.glob('*.pth') if 'mask' not in p.name.lower()]
        if len(candidates)!=1:raise ValueError(f'Expected one PolyRoom checkpoint: {candidates}')
        checkpoint=candidates[0]
    saved=torch.load(checkpoint,map_location='cpu');weights=saved.get('model',saved.get('state_dict',saved))
    missing,unexpected=model.load_state_dict(weights,strict=False)
    # The published CAGE ResNet checkpoint contains an unused linesegs_embed
    # head absent from the published forward source. Match the official eval's
    # non-strict loading, but require every active model tensor to be present.
    allowed=[k for k in unexpected if a.method=='cage' and k.startswith('linesegs_embed.layers.')]
    if missing or set(unexpected)!=set(allowed):raise ValueError(f'Incompatible active checkpoint tensors: missing={missing}, unexpected={unexpected}')
    if a.method=='cage':
        from util.edge_utils import remove_short_edges,get_corners_from_edges,merge_points
    else:
        from util.poly_ops import resort_corners,dp_unicode_instance
        from models.roomformer import calculate_angles
        from shapely.geometry import Polygon
        merge_points=extracted_function(source/'engine.py','merge_points',{'np':np,'cv2':cv2,'math':math})
        detector,infer_masks=mask_initializer(folder)
    floors=[]
    for meta in json.loads(Path(a.manifest).read_text()):
        data=np.load(meta['file']);density=data['density'];image=(density*255).astype(np.uint8);cv2.imwrite(str(Path(meta['file']).with_suffix('.png')),image)
        sample=torch.from_numpy(image[None].astype(np.float32)/255).cuda();started=time.perf_counter();initial=[]
        with torch.no_grad():
            if a.method=='cage':out,_=model([sample])
            else:
                prediction=infer_masks(detector,np.repeat(image[:,:,None],3,axis=2));masks=prediction.pred_instances.masks[prediction.pred_instances.scores>.6][:20]
                for mask in masks:
                    contours,_=cv2.findContours(mask.cpu().numpy().astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
                    for contour in contours:
                        approx=cv2.approxPolyDP(contour,epsilon=5,closed=True)
                        if len(approx)>=4:initial.append(resort_corners(approx.reshape(-1)).reshape(-1,2))
                keep=[]
                for polygon in sorted(initial,key=lambda p:Polygon(p).area,reverse=True):
                    p=Polygon(polygon).buffer(.01)
                    if all(p.intersection(Polygon(q).buffer(.01)).area/max(p.union(Polygon(q).buffer(.01)).area,1e-9)<=.6 for q in keep):keep.append(polygon)
                initial=keep[:20];encoded,_=dp_unicode_instance(initial);out=model([sample],[encoded])
        scores=out['pred_logits'][0].sigmoid();coords=out['pred_coords'][0];polygons=[]
        mask=scores>(.5 if a.method=='cage' else .1)
        if a.method=='polyroom':mask &= abs(calculate_angles(coords))<math.cos(math.pi/6)
        for i in range(len(coords)):
            valid=coords[i][mask[i]].cpu().numpy()*255;prob=scores[i][mask[i]].cpu().numpy()
            if a.method=='cage' and len(valid):
                valid,prob=remove_short_edges(valid,prob);valid=get_corners_from_edges(np.around(valid).astype(np.int32),prob,10);valid=merge_points(np.around(valid).astype(np.int32),2)
            elif a.method=='polyroom' and len(valid)>3:valid=merge_points(np.around(valid).astype(np.int32),10)
            if len(valid)>=4:
                if a.method=='polyroom' and Polygon(valid).area<100:continue
                polygons.append(np.asarray(valid).tolist())
        floors.append({'polygons':polygons,'initial_mask_polygons':[p.tolist() for p in initial],'seconds':time.perf_counter()-started,
                       'raw_scores':scores.cpu().tolist(),'raw_coordinates':coords.cpu().tolist()})
    audit={'official_repository':name,'checkpoint':str(checkpoint),'checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
           'strict_checkpoint_load':not bool(unexpected),'all_active_tensors_loaded':True,'unused_checkpoint_keys':unexpected,'torch_version':torch.__version__,'device':torch.cuda.get_device_name(0),
           'attention_backend':'upstream ms_deform_attn_core_pytorch on CUDA; same mathematical forward, not compiled kernel',
           'inference_adapter_patch':str(adapter/'adaptation.patch'),'pretrained_only':True,'fine_tuning':False,
           'initialization':'official supplied Mask2Former checkpoint and contour initialization' if a.method=='polyroom' else 'official learned queries',
           'domain':'synthetic B-rep surface density; distribution differs from scanned Structured3D'}
    Path(a.output).write_text(json.dumps({'floors':floors,'audit':audit}))

if __name__=='__main__':main()
