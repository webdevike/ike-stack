"""Background-only audit of an opaque mesh collection. Never save the source."""
import bpy, sys, json, argparse, itertools, hashlib
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cuts import contour_counts
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
if not bpy.app.background: raise RuntimeError('Use a separate background Blender process')
p=argparse.ArgumentParser()
for k in ('model','profile','out','version'):p.add_argument('--'+k,required=True)
p.add_argument('--previous')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
cfg=json.loads(Path(args.profile).read_text())
v=cfg['versions'][args.version]
out=Path(args.out).resolve()
out.mkdir(exist_ok=False,parents=True)
with bpy.data.libraries.load(str(Path(args.model).resolve())) as (src,dst):
    assert v['collection'] in src.collections,src.collections
    dst.collections=[v['collection']]
g=dst.collections[0]
s=bpy.context.scene
for obj in list(s.objects):obj.hide_render=True
s.collection.children.link(g)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
W,H=cfg['size']
unit=cfg['pixels_per_unit']
origin=Vector(v['origin'])
aliases=v.get('aliases',{})
def key(o):return aliases.get(o.name.removeprefix(v.get('prefix','')),o.name.removeprefix(v.get('prefix','')))
# Project a copy of each vertex into camera coordinates. Keep world measurements intact.
projection=cfg.get('projection','front')
if 'azimuth' in cfg:
    angle=cfg['azimuth']
    if projection!='orbit' or not 0<=angle<360:
        raise ValueError('Use projection orbit and azimuth in [0,360)')
    # Snap cardinal axes to keep registered profile projections exact.
    radians=np.deg2rad(angle)
    right=(round(float(np.cos(radians)),12),round(float(np.sin(radians)),12),0)
else:
    right={'front':(1,0,0),'back':(-1,0,0),'fromX':(0,1,0),'fromMinusX':(0,-1,0),'top':(1,0,0)}[projection]
basis=Matrix((right,(-right[1],right[0],0),(0,0,1)))
if projection=='top':basis=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
parts={}; data={}; warnings=[]
cx,cy=cfg['anchor']
cuts={}
for label,part,axis,first,last,step in cfg.get('sections',[]):
    if label in cuts or axis not in ('x','y') or not (0<=min(first,last)<=max(first,last)<(W if axis=='x' else H)):
        raise ValueError(f'Invalid section label or range: {label}')
    cuts[label]=None
for obj in g.all_objects:
    if obj.type=='EMPTY':continue
    if obj.type!='MESH' or obj.hide_render:
        warnings.append('Skipped hidden or non-mesh '+obj.name);continue
    k=key(obj)
    assert k not in parts,k
    e=obj.evaluated_get(dg); m=e.to_mesh()
    verts=[e.matrix_world@a.co-origin for a in m.vertices]
    world=np.array(verts)
    verts=[basis@point for point in verts]
    tree=BVHTree.FromPolygons(verts,[f.vertices[:] for f in m.polygons])
    xyz=np.array(verts)
    lo=xyz.min(0); hi=xyz.max(0)
    for label,part,axis,first,last,step in cfg.get('sections',[]):
        if k!=part:continue
        m.calc_loop_triangles()
        positions=np.array(range(first,last+(1 if step>0 else -1),step))+.5
        planes=(positions-cx)/unit if axis=='x' else (cy-positions)/unit
        cuts[label]=contour_counts(xyz,[tri.vertices[:] for tri in m.loop_triangles],
                                    0 if axis=='x' else 2,planes)
    import bmesh
    bm=bmesh.new();bm.from_mesh(m)
    opened=sum(not a.is_manifold for a in bm.edges)
    bm.free()
    parts[k]=(tree,lo,hi)
    data[k]=dict(mesh=obj.name,center=((world.min(0)+world.max(0))/2).round(5).tolist(),dimensions=np.ptp(world,axis=0).round(5).tolist(),faces=len(m.polygons),nonmanifold=opened,contacts=[])
    if opened:warnings.append(f'{k} has {opened} non-manifold edges')
    e.to_mesh_clear()
assert parts
for a,b in itertools.combinations(parts,2):
    t,l,h=parts[a];u,i,j=parts[b]
    if np.all(h>=i) and np.all(j>=l) and t.overlap(u):
        data[a]['contacts'].append(b);data[b]['contacts'].append(a)
for k,d in data.items():
    if not d['contacts'] and len(parts)>1:warnings.append('No detected surface crossings for '+k)
for mode in ('require','avoid'):
    for a,b in cfg.get(mode,[]):
        if a not in data or b not in data:warnings.append('Unmapped pair '+a+' / '+b)
        elif (b in data[a]['contacts']) != (mode=='require'):
            warnings.append(('Missing contact ' if mode=='require' else 'Unexpected crossing ')+a+' / '+b)
# Orthographic rays along camera-local +Y. Keep each part isolated before computing nearest hits.
start=float(min(l[1] for t,l,h in parts.values())-1)
keys=sorted(parts)
owner=np.full((H,W),-1,np.int16)
depth=np.full((H,W),np.inf,np.float32)
masks={}
for idx,k in enumerate(keys):
    t,l,h=parts[k]
    x0,y0=np.floor([cx+l[0]*unit,cy-h[2]*unit]).astype(int)
    x1,y1=np.ceil([cx+h[0]*unit,cy-l[2]*unit]).astype(int)
    if x0<0 or y0<0 or x1>W or y1>H:warnings.append('Clipped frame '+k)
    x0=max(0,x0);y0=max(0,y0);x1=min(W,x1);y1=min(H,y1)
    if x1<=x0 or y1<=y0:continue
    xs=[(x+.5-cx)/unit for x in range(x0,x1)]
    zlist=[(cy-y-.5)/unit for y in range(y0,y1)]
    distances=np.array([[t.ray_cast((x,start,z),(0,1,0))[3] for x in xs] for z in zlist],dtype=np.float32)
    sub=depth[y0:y1,x0:x1];win=distances<sub
    owner[y0:y1,x0:x1][win]=idx;sub[win]=distances[win]
    masks[k]=(x0,y0,np.isfinite(distances))
def bounds(mask):
    y,x=np.where(mask)
    return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None
for idx,k in enumerate(keys):
    if k not in masks:continue
    x,y,mask=masks[k];h,w=mask.shape
    visible=owner==idx
    counts=np.bincount(owner[y:y+h,x:x+w][mask],minlength=len(keys))
    n=int(mask.sum())
    data[k].update(px=n,visible_px=int(counts[idx]),visible=round(float(counts[idx])/max(n,1),5),box=bounds(visible),blocked_by={keys[j]:int(c) for j,c in enumerate(counts) if c and j!=idx})
    if k in cfg.get('tip_count',{}) and n:
        # Select extreme points in normalized projection, then test local survival.
        yy,xx=np.where(mask)
        count=cfg['tip_count'][k]
        pts=[]
        for angle in np.arange(count)*(2*np.pi/count):
            score=(xx-xx.mean())*np.sin(angle)/w-(yy-yy.mean())*np.cos(angle)/h
            j=score.argmax()
            local=(xx-xx[j])**2+(yy-yy[j])**2<=max(2,.08*min(h,w))**2
            keep=float(visible[yy[local]+y,xx[local]+x].mean())
            pts.append([int(xx[j]+x),int(yy[j]+y),round(keep,3)])
        data[k]['tips']=pts
        lost=sum(q[2]<.5 for q in pts)
        if lost:warnings.append(f'{k} has {lost} obscured tips of {count}')
    if n<20:warnings.append('Insufficient sample '+k)
for k in cfg.get('inventory',[]):
    if k not in data:warnings.append('Missing expected part '+k)
for k,minimum in cfg.get('minimum',{}).items():
    if data.get(k,{}).get('visible',-1)<minimum:warnings.append('Visibility below target '+k)
for k,target in cfg.get('boxes',{}).items():
    b=data.get(k,{}).get('box')
    if not b:warnings.append('No visible target '+k);continue
    error=max(abs(a-z) for a,z in zip(b,target))
    data[k]['max_edge_error']=error
    if error>cfg.get('tolerance',10):warnings.append(f'{k} outline edge off by {error}px')
for k,runs in cfg.get('silhouettes',{}).items():
    if k not in data:
        warnings.append('Missing silhouette '+k)
        continue
    target=np.zeros((H,W),bool)
    for y,left,right in runs:target[y,left:right]=True
    actual=owner==keys.index(k)
    overlap=np.count_nonzero(target & actual)
    score=overlap/max(1,np.count_nonzero(target | actual))
    data[k]['iou']=round(score,4)
    data[k]['target_pixels']=int(target.sum())
    if score<cfg.get('min_iou',.65):warnings.append(f'{k} silhouette overlap {score:.1%}')
samples=[]
for label,k,x,edge,target_y in cfg.get('samples',[]):
    assert edge in ('top','bottom')
    rows=np.where(owner[:,x]==keys.index(k))[0] if k in keys else []
    measured=int(rows[0 if edge=='top' else -1]) if len(rows) else None
    samples.append([label,k,x,edge,target_y,measured])
    if measured is None or abs(target_y-measured)>cfg.get('tolerance',10):
        warnings.append(f'{label} at x={x} expected {target_y}, found {measured}')
# Compare visible spans and relative offsets without requiring identical crop margins.
landmarks=[]
def feature(spec):
    names,metric=spec
    if any(name not in data for name in names):return None
    boxes=[data[name].get('box') for name in names]
    if not boxes or any(box is None for box in boxes):return None
    left,top,right,bottom=zip(*boxes)
    x,y,r,b=min(left),min(top),max(right),max(bottom)
    return dict(left=x,top=y,right=r,bottom=b,width=r-x,height=b-y,
                cx=(x+r)/2,cy=(y+b)/2)[metric]

for target in cfg.get('landmarks',[]):
    value=feature(target['measure'])
    if 'minus' in target:
        other=feature(target['minus'])
        value=None if value is None or other is None else value-other
    delta=None if value is None else value-target['expected']
    tolerance=target.get('tolerance',cfg.get('tolerance',10))
    review=delta is None or abs(delta)>tolerance
    landmarks.append(dict(target,actual=value,delta=delta,review=review))
    if review:
        reason='hidden' if delta is None else f'{delta:+g}px'
        warnings.append(f"{target['label']} ({target.get('role','primary')}): {reason}")
# Check connected assemblies too. An entire disconnected accessory can have valid internal contacts.
remaining=set(keys);islands=[]
while remaining:
    seed=remaining.pop();cluster={seed};queue=[seed]
    while queue:
        n=queue.pop()
        for k in data[n]['contacts']:
            if k in remaining:remaining.remove(k);cluster.add(k);queue.append(k)
    islands.append(sorted(cluster))
if len(islands)>1:warnings.append(f'{len(islands)} independent groups in the surface contact graph')

previous=None
if args.previous:
    prev=json.loads(Path(args.previous).read_text())
    assert prev.get('projection','front')==projection,'Incompatible projection'
    assert prev['frame']==[W,H,cx,cy,unit],'Incompatible camera'
    previous=prev['version']
    for k,d in prev['parts'].items():
        if k not in data:warnings.append('Missing prior component '+k);continue
        if 'iou' in d and 'iou' in data[k]:
            loss=d['iou']-data[k]['iou']
            if loss>cfg.get('drop',.1):warnings.append(f'{k} silhouette overlap fell by {loss:.1%}')
        if d.get('px',0)<30:continue
        change=data[k].get('visible',0)-d['visible']
        data[k]['change_pp']=round(100*change,1)
        if change<-cfg.get('drop',.1):warnings.append(f'{k} lost {-100*change:.1f} percentage points of visibility')
sections=[]
for label,part,axis,first,last,step in cfg.get('sections',[]):
    mask=owner==keys.index(part)
    rows=[]
    for pos in range(first,last+(1 if step>0 else -1),step):
        line=mask[:,pos] if axis=='x' else mask[pos,:]
        spans=np.flatnonzero(np.diff(np.r_[False,line,False])).reshape(-1,2)
        rows.append(dict(at=pos,contours=cuts[label][len(rows)],spans=spans.tolist(),gaps=(spans[1:,0]-spans[:-1,1]).tolist()))
    if not rows:raise ValueError(f'Empty section range: {label}')
    sections.append(dict(label=label,part=part,axis=axis,rows=rows))
probes=[]
for label,x,y in cfg.get('probes',[]):
    if not (0<=x<W and 0<=y<H):raise ValueError(f'Probe outside frame: {label}')
    idx=owner[y,x]
    probes.append(dict(label=label,x=x,y=y,part=keys[idx] if idx>=0 else None,
        relief_px=round(-(start+float(depth[y,x]))*unit,2) if idx>=0 else None))
by_label={t['label']:t for t in probes}
if len(by_label)!=len(probes):raise ValueError('Duplicate depth probe')
for label,a,b,minimum,maximum in cfg.get('relief_ranges',[]):
    x,y=(by_label[key]['relief_px'] for key in (a,b))
    if x is None or y is None:
        warnings.append(f'{label}: missing depth sample')
    elif not minimum<=x-y<=maximum:
        warnings.append(f'{label}: {x-y:.2f}px outside [{minimum}, {maximum}]')
for label,minimum in cfg.get('minimum_peak_contours',{}).items():
    values=[v for v in cuts[label] if v is not None]
    if not values or max(values)<minimum:
        warnings.append(f'{label}: peak of {max(values,default=0)} contours, expected at least {minimum}')
cues=cfg.get('visual_cues',[])
if not isinstance(cues,list) or any(not isinstance(c,str) or not c.strip() for c in cues):
    raise ValueError('visual_cues must be a list of nonempty strings')
report=dict(visual_cues=cues,sections=sections,probes=probes,projection=projection,landmarks=landmarks,samples=samples,groups=islands,version=args.version,previous=previous,frame=[W,H,cx,cy,unit],source_sha256=hashlib.sha256(Path(args.model).read_bytes()).hexdigest(),parts=data,checks=warnings)
if 'azimuth' in cfg:
    report['azimuth']=angle
(out/'profile.json').write_text(json.dumps(cfg,indent=2))
(out/'metrics.json').write_text(json.dumps(report,indent=2))
print(len(parts),'meshes',warnings)
# Projected segmentation for external comparison, little-endian indices into sorted keys.
owner.astype('<i2').tofile(out/'owners.i16')
cam=bpy.data.cameras.new('Review');camera=bpy.data.objects.new('Review',cam)
s.collection.objects.link(camera);s.camera=camera;cam.type='ORTHO'
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
sh=s.display.shading;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD'
assert all(q[0]!=projection for q in cfg.get('views',[])),'Duplicate primary view name'
inverse=basis.transposed()
primary=[projection,inverse@Vector((0,-1,0)),inverse@Vector(((W/2-cx)/unit,0,(cy-H/2)/unit)),max(W,H)/unit,[W,H]]
camera_basis=inverse@Matrix(((1,0,0),(0,0,-1),(0,1,0)))
for label,vec,focus,width,res in [primary]+cfg.get('views',[]):
    assert label.replace('-','').isalnum()
    camera.location=origin+Vector(focus)+Vector(vec).normalized()*20
    camera.rotation_euler=camera_basis.to_euler() if label==projection else (-Vector(vec)).to_track_quat('-Z','Y').to_euler()
    cam.ortho_scale=width;s.render.resolution_x,s.render.resolution_y=res
    s.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
