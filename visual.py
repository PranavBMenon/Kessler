import pyvista as pv
import numpy as np
from pyvista import examples
import compute
import sqlite3 as sql
from datetime import datetime,timezone

conn=sql.connect("Kessler.py")
cursor=conn.cursor()
start=datetime.now(timezone.utc)
velocity,position=compute.get_trajectory(25544,5641,"seconds",start)
position=np.array(position)
orbit=pv.lines_from_points(position)
earth=examples.planets.load_planet(radius=6378.137)
texture=examples.load_globe_texture()
plotter = pv.Plotter()
plotter.add_mesh(earth,texture=texture)
plotter.add_mesh(orbit,color="orange",line_width=1)
plotter.add_axes()
plotter.show()