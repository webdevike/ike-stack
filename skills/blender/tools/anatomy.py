"""Measure named digit pairs in real mesh sections of an open, extended hand."""
import hashlib
import json
import math
from pathlib import Path
import sys


def validate(hands):
    if not isinstance(hands, dict) or not hands:
        raise ValueError("Expected named hand profiles")
    for name, hand in hands.items():
        digits = hand['digits']
        order = hand['order']
        if (not name or not hand['mesh'] or len(order) < 2 or len(order) != len(set(order))
                or set(order) != set(digits)):
            raise ValueError(f'{name} needs a mesh and all digits in web order')
        if type(hand['samples']) is not int or not 16 <= hand['samples'] <= 1024:
            raise ValueError('Use 16–1024 stations per pair')
        if len(hand['min_free']) != len(order)-1 or not all(0 < v <= 1 for v in hand['min_free']):
            raise ValueError('Declare a distal free fraction per adjacent pair')
        if not 0 <= hand['gap'] < math.inf:
            raise ValueError('Invalid clearance')
        axes = hand['axes']
        if len(axes) != 3 or len(hand['origin']) != 3 or not all(map(math.isfinite, hand['origin'])):
            raise ValueError('Expected three axes and a world origin')
        for i, axis in enumerate(axes):
            if len(axis) != 3 or not math.isclose(math.hypot(*axis), 1, abs_tol=1e-5):
                raise ValueError('Expected unit axes')
            for prev in axes[:i]:
                if abs(sum(a*b for a,b in zip(axis,prev))) > 1e-5:
                    raise ValueError('Expected perpendicular axes')
        for digit, path in digits.items():
            if (len(path) < 3 or not all(len(p)==3 and all(map(math.isfinite,p)) for p in path)
                    or any(a[0]>=b[0] for a,b in zip(path,path[1:]))):
                raise ValueError(f'{digit} needs increasing base, joint and tip landmarks')
        for a,b in zip(order,order[1:]):
            if min(digits[a][-1][0],digits[b][-1][0]) <= max(digits[a][0][0],digits[b][0][0]):
                raise ValueError(f'{a} and {b} do not share a usable span')
        for digit, limits in hand.get('limits',{}).items():
            if digit not in digits:
                raise ValueError('Unknown digit '+digit)
            for key,(lo,hi) in limits.items():
                if key not in ('length','angle','width','taper','bend') or not 0 <= lo <= hi < math.inf:
                    raise ValueError('Invalid range '+key)
    if len(set(h['mesh'] for h in hands.values())) != len(hands):
        raise ValueError('Each hand must bind its own mesh')


def section(vertices, faces, at):
    """Trace closed loops using mesh edges as vertices of the cut graph."""
    edges,points = {},{}
    for tri in faces:
        hits=[]
        for i,j in zip(tri,(tri[1],tri[2],tri[0])):
            a,b=vertices[i],vertices[j]
            if (a[0]<at)==(b[0]<at):
                continue
            key=min(i,j),max(i,j)
            hits.append(key)
            t=(at-a[0])/(b[0]-a[0])
            points[key]=(a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2]))
        if hits:
            a,b=hits
            edges.setdefault(a,[]).append(b)
            edges.setdefault(b,[]).append(a)
    if any(len(v)!=2 for v in edges.values()):
        return []
    loops=[]
    while edges:
        key=next(iter(edges))
        loop=[]
        while key in edges:
            loop.append(points[key])
            a,b=edges.pop(key)
            key=a if a in edges else b
        loops.append(loop)
    return loops


def contains(poly, point):
    x,y=point
    inside=False
    for (u,v),(s,t) in zip(poly,poly[1:]+poly[:1]):
        if (v>y)!=(t>y) and x < u+(s-u)*(y-v)/(t-v):
            inside=not inside
    return inside


def clearance(a,b):
    """Exact planar gap for disjoint simple polygons. Detect crossed shells too."""
    def point_gap(p,q,r):
        x,y=p[0]-q[0],p[1]-q[1]
        u,v=r[0]-q[0],r[1]-q[1]
        t=min(1,max(0,(x*u+y*v)/(u*u+v*v or 1)))
        return math.hypot(x-u*t,y-v*t)
    def side(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if contains(a,b[0]) or contains(b,a[0]):
        return 0
    best=math.inf
    for p,q in zip(a,a[1:]+a[:1]):
        for r,s in zip(b,b[1:]+b[:1]):
            if side(p,q,r)*side(p,q,s)<0 and side(r,s,p)*side(r,s,q)<0:
                return 0
            best=min(best,point_gap(p,r,s),point_gap(r,p,q))
    return best


def interpolate(path,at):
    for a,b in zip(path,path[1:]):
        if a[0]<=at<=b[0]:
            t=(at-a[0])/(b[0]-a[0])
            return tuple(a[i]+t*(b[i]-a[i]) for i in (1,2))
    raise ValueError('Outside landmark path')


def locate(loops,seed):
    hits=[i for i,loop in enumerate(loops) if contains(loop,seed)]
    return hits[0] if len(hits)==1 else None


def pair(hand, a, b, required, cut):
    paths=[hand['digits'][k] for k in (a,b)]
    start=max(p[0][0] for p in paths)
    stop=min(p[-1][0] for p in paths)
    n=hand['samples']
    rows=[]
    for i in range(n):
        at=start+(stop-start)*(i+.5)/n
        loops=cut(at)
        seeds=[interpolate(p,at) for p in paths]
        left,right=[locate(loops,p) for p in seeds]
        gap=None
        if left is None or right is None:
            state='unknown'
        elif left==right:
            state='shared'
        else:
            gap=clearance(loops[left],loops[right])
            state='free' if gap>0 and gap>=hand['gap'] else 'tight'
        row=dict(at=at,state=state,gap=gap,seeds=seeds)
        if i in {int(n*.5),int(n*.8),n-1}:
            row['loops']=loops
        rows.append(row)
    run=0
    for row in reversed(rows):
        if row['state']!='free':
            break
        run+=1
    distal=rows[-math.ceil(required*n):]
    bad=any(r['state'] in ('shared','tight') for r in distal)
    missing=any(r['state']=='unknown' for r in rows)
    return dict(digits=[a,b],span=[start,stop],min_free=required,free_fraction=run/n,
                free_start=stop-(stop-start)*run/n if run else None,
                status='fail' if bad else 'incomplete' if missing else 'pass',samples=rows)


def angle(u,v):
    den=math.hypot(*u)*math.hypot(*v)
    return math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(u,v))/den))))


def shape(path,cut):
    segments=[tuple(y-x for x,y in zip(a,b)) for a,b in zip(path,path[1:])]
    direction=[b-a for a,b in zip(path[0],path[-1])]
    out=dict(length=sum(math.hypot(*u) for u in segments),angle=angle(direction,[1,0,0]),
             bend=max(angle(u,v) for u,v in zip(segments,segments[1:])))
    out['joints_inside']=[locate(cut(p[0]),p[1:]) is not None for p in path[1:-1]]
    widths=[]
    for t in (.70,.92):
        x=path[0][0]+t*direction[0]
        loops=cut(x)
        k=locate(loops,interpolate(path,x))
        if k is None:
            return out
        poly=loops[k]
        area=abs(sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1])))/2
        widths.append(2*math.sqrt(area/math.pi))
    if widths[0]>0:
        out.update(width=widths[0],taper=widths[1]/widths[0])
    return out


def inspect_hand(hand, cut):
    order=hand['order']
    pairs=[pair(hand,a,b,t,cut) for a,b,t in zip(order,order[1:],hand['min_free'])]
    failures,errors=[],[]
    for p in pairs:
        label='/'.join(p['digits'])
        if p['status']=='fail':
            failures.append(f"{label} free to tip {p['free_fraction']:.1%}, need {p['min_free']:.1%}")
        if any(s['state']=='unknown' for s in p['samples']):
            errors.append(label+' unresolved sections')
    shapes={k:shape(path,cut) for k,path in hand['digits'].items()}
    for digit,metrics in shapes.items():
        if not all(metrics['joints_inside']):
            errors.append(digit+' joint outside a unique section')
        for key,(lo,hi) in hand.get('limits',{}).get(digit,{}).items():
            if key not in metrics:
                errors.append(f'{digit} missing {key}')
            elif not lo<=metrics[key]<=hi:
                failures.append(f'{digit} {key} {metrics[key]:.3g} outside [{lo}, {hi}]')
    return dict(pairs=pairs,shapes=shapes,failures=failures,errors=errors)


def evaluate_mesh(ob, hand, scale):
    import numpy as np
    mesh=ob.to_mesh()
    try:
        mesh.calc_loop_triangles()
        world=np.array([ob.matrix_world@v.co for v in mesh.vertices])
        vertices=(world-hand['origin'])@np.array(hand['axes']).T*scale
        faces=np.array([t.vertices[:] for t in mesh.loop_triangles],dtype=int)
        coords=vertices[:,0]
        low,high=coords[faces].min(axis=1),coords[faces].max(axis=1)
        points=vertices.tolist()
        def cut(x):
            if np.any(coords==x):
                x=math.nextafter(x,math.inf)
            return section(points,faces[(low<x)&(high>x)].tolist(),x)
        return inspect_hand(hand,cut)
    finally:
        ob.to_mesh_clear()


def main():
    import bpy
    if not bpy.app.background:
        raise RuntimeError('Use background Blender')
    config,output=map(Path,sys.argv[sys.argv.index('--')+1:])
    source=Path(bpy.data.filepath)
    model_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    raw=config.read_bytes()
    plan=json.loads(raw)
    validate(plan['hands'])
    scale=plan['frame']['pixels_per_unit']
    if not 0<scale<math.inf:
        raise ValueError('Invalid scale')
    group=bpy.context.scene.collection.children_recursive
    collection=next(c for c in group if c.name==plan['binding']['collection'])
    dg=bpy.context.evaluated_depsgraph_get()
    results={}
    for label,hand in plan['hands'].items():
        obj=collection.all_objects.get(hand['mesh'])
        if obj is None or obj.type!='MESH' or obj.hide_render or obj.name not in bpy.context.view_layer.objects:
            results[label]=dict(errors=['Missing or excluded hand mesh'],failures=[])
        else:
            results[label]=evaluate_mesh(obj.evaluated_get(dg),hand,scale)
    if hashlib.sha256(source.read_bytes()).hexdigest()!=model_hash:
        raise ValueError('Source changed during audit')
    result=dict(model=model_hash,plan=hashlib.sha256(raw).hexdigest(),hands=results)
    for k in ['failures','errors']:
        result[k]=[name+' '+msg for name,r in results.items() for msg in r[k]]
    result['status']='fail' if result['failures'] else 'incomplete' if result['errors'] else 'pass'
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
    print(result['status'],result['failures'],result['errors'])


if __name__=='__main__':
    main()
