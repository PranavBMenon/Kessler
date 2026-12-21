import pyvista as pv
import numpy as np
from pyvista import examples
import compute
import sqlite3 as sql

conn=sql.connect("Kessler.py")
cursor=conn.cursor()
velocity,position=compute.get_trajectory(25544,1441)
position=np.array(position)
orbit=pv.lines_from_points(position)
orbit_tube=orbit.tube(radius=20,n_sides=16)
earth=examples.planets.load_planet(radius=6378.137)
texture=examples.load_globe_texture()
plotter = pv.Plotter()
plotter.add_mesh(earth,texture=texture)
plotter.add_mesh(orbit_tube,color="orange",line_width=1)
plotter.add_axes()
plotter.show()