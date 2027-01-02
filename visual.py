import pyvista as pv
import numpy as np
from pyvista import examples
import compute
import sqlite3 as sql
from datetime import datetime,timezone


earth=examples.load_globe()
earth.scale(6371, inplace=True)
texture=examples.load_globe_texture()
plt = pv.Plotter()
plt.add_mesh(earth,texture=texture,smooth_shading=True)
plt.add_axes()
plt.show()
