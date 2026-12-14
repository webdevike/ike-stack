"""Visible semantic contours in registered screen pixels. No Blender dependency."""
from array import array
import base64
import html
import sys


def validate(curves, size):
    if not curves:
        raise ValueError("Declare the important contours")
    for name, (parts, edge, tolerance, points) in curves.items():
        if not name or not parts or edge not in ('top','bottom','left','right') or not 0 <= tolerance < max(size):
            raise ValueError(name)
        w,h = size if edge in ('top','bottom') else size[::-1]
        if len(points)<3 or len({x for x,y in points}) != len(points):
            raise ValueError(f"{name} needs at least three distinct stations")
        for x,y in points:
            if not (isinstance(x,int) and 0<=x<w and 0<=y<h):
                raise ValueError(f"{name} outside frame")


def measure(curves, size, keys, raw):
    validate(curves,size)
    w,h=size
    owners=array('h',raw)
    if sys.byteorder!='little':
        owners.byteswap()
    if len(owners)!=w*h or min(owners)<-1 or max(owners)>=len(keys):
        raise ValueError("Invalid owner buffer")
    for name,(parts,edge,limit,points) in curves.items():
        ids={keys.index(k) for k in parts}
        extreme=min if edge in ('left','top') else max
        for at,target in points:
            line=owners[at::w] if edge in ('top','bottom') else owners[at*w:(at+1)*w]
            value=extreme((i for i,n in enumerate(line) if n in ids),default=None)
            yield name,at,target,value,limit


def overlay(image, size, curves, measured=()):
    w,h=size
    mime='png' if image.startswith(b'\x89PNG') else 'jpeg'
    body=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
          f'<image width="{w}" height="{h}" href="data:image/{mime};base64,{base64.b64encode(image).decode()}"/>']
    def dot(name,at,v,color):
        if v is None:
            return
        x,y=(at,v) if curves[name][1] in ('top','bottom') else (v,at)
        body.append(f'<circle cx="{x}" cy="{y}" r="2.3" fill="{color}" stroke="black" stroke-width=".5"><title>{html.escape(name)} {x},{y}</title></circle>')
    for name,(_,_,_,points) in curves.items():
        for at,v in points:
            dot(name,at,v,'cyan')
    for name,at,_,v,_ in measured:
        dot(name,at,v,'#ff4081')
    return ''.join(body)+'</svg>'
