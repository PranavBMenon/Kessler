import pyvista as pv
import numpy as np
from pyvista import examples

earth=examples.planets.load_planet(radius=6378.137)
texture=examples.load_globe_texture()
plotter = pv.Plotter()
plotter.add_mesh(earth,texture=texture)
plotter.show()