"""Count closed mesh contours crossing parallel planes, independent of occlusion."""
import numpy as np


def contour_counts(vertices, triangles, axis, positions):
    """Return None on open/branched cuts. Use off-vertex planes on manifold inputs."""
    coords = vertices[:, axis]
    faces = np.asarray(triangles, dtype=np.int32)
    low = coords[faces].min(axis=1)
    high = coords[faces].max(axis=1)
    results = []
    for pos in positions:
        # Each cut endpoint is identified by the source mesh edge it intersects.
        if np.any(coords == pos):
            results.append(None)
            continue
        edges = {}
        for tri in faces[(low < pos) & (high > pos)].tolist():
            hits = []
            for i, j in zip(tri, (tri[1], tri[2], tri[0])):
                if (coords[i] < pos) != (coords[j] < pos):
                    hits.append((min(i, j), max(i, j)))
            a, b = hits
            edges.setdefault(a, []).append(b)
            edges.setdefault(b, []).append(a)
        if any(len(row) != 2 for row in edges.values()):
            results.append(None)
            continue
        count = 0
        while edges:
            count += 1
            queue = [next(iter(edges))]
            while queue:
                queue.extend(edges.pop(queue.pop(), ()))
        results.append(count)
    return results
