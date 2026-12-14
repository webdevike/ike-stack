"""Run with NumPy, or Blender in background mode."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cuts import contour_counts

# Two disconnected tetrahedra, one directly behind the other.
v=np.array([[0.,0,0],[2,0,0],[0,2,0],[0,0,2]])
f=np.array([[0,1,2],[0,1,3],[0,2,3],[1,2,3]])
assert contour_counts(v,f,0,[-1,0,1,3])==[0,None,1,0]
assert contour_counts(v,f[:-1],0,[1])==[None]
assert contour_counts(np.vstack((v,v+[0,4,0])),np.vstack((f,f+4)),0,[1])==[2]
print('Section controls passed')
