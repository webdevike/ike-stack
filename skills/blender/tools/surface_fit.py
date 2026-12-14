"""Blender helpers. All rays, offsets and distances are in world space."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def surface(objects, depsgraph):
    vertices, faces = [], []
    for obj in objects:
        ob = obj.evaluated_get(depsgraph)
        mesh = ob.to_mesh()
        try:
            offset = len(vertices)
            vertices.extend(ob.matrix_world @ v.co for v in mesh.vertices)
            faces.extend(tuple(offset+i for i in f.vertices) for f in mesh.polygons)
        finally:
            ob.to_mesh_clear()
    if not faces:
        raise ValueError("Empty support")
    return BVHTree.FromPolygons(vertices, faces)


def fit(tree, origins, direction, offset=0):
    ray = Vector(direction).normalized()
    if not ray.length:
        raise ValueError("Zero direction")
    result = []
    for origin in origins:
        point, normal, _, _ = tree.ray_cast(Vector(origin), ray)
        if point is None:
            raise ValueError(f"No support at {origin}")
        result.append(point - offset * ray)
    return result


def self_crossings(obj, depsgraph):
    tree = surface([obj], depsgraph)
    ob = obj.evaluated_get(depsgraph)
    mesh = ob.to_mesh()
    try:
        sets = [set(p.vertices) for p in mesh.polygons]
        return [(a,b) for a,b in tree.overlap(tree) if a<b and sets[a].isdisjoint(sets[b])]
    finally:
        ob.to_mesh_clear()
