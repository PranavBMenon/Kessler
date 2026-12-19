from datetime import datetime, timezone

import numpy as np
import pyvista as pv
from sgp4 import omm
from sgp4.api import Satrec,jday
import data_acquisition

RADIUS = 6371 
TEXTURE_PATH = "Images/bluemarble-2048.png"
speed=60
update_ms=50

def gmst_radians(now):
    jd = 2440587.5 + now.timestamp() / 86400
    return np.radians((280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360)


def build_earth(gmst, n_lat=181, n_lon=361):
    lat = np.linspace(np.pi / 2, -np.pi / 2, n_lat)
    lon = np.linspace(-np.pi, np.pi, n_lon)
    lon_grid, lat_grid = np.meshgrid(lon, lat)


    lon_rot = lon_grid + gmst
    x = RADIUS * np.cos(lat_grid) * np.cos(lon_rot)
    y = RADIUS * np.cos(lat_grid) * np.sin(lon_rot)
    z = RADIUS * np.sin(lat_grid)

    grid = pv.StructuredGrid(x, y, z)

    u = (lon_grid + np.pi) / (2 * np.pi)
    v = (lat_grid + np.pi / 2) / np.pi
    uv = np.column_stack([u.ravel(order="F"), v.ravel(order="F")])

    try:
        grid.active_texture_coordinates = uv
    except AttributeError:         
        grid.t_coords = uv
    return grid


if __name__ == "__main__":
    now = datetime.now(timezone.utc)
    x, y, z = data_acquisition.pos_timestamp()

    earth = build_earth(gmst_radians(now))
    texture = pv.read_texture(TEXTURE_PATH)

    orbit = pv.lines_from_points(np.column_stack([x, y, z]))
    for i,j,k in x,y,z:
        marker=pv.Sphere(radius=150,center=(x[0],y[0],z[0]))
    plotter = pv.Plotter()
    plotter.set_background("black")
    plotter.add_mesh(earth, texture=texture, smooth_shading=True)
    plotter.add_mesh(orbit, color="cyan", line_width=4, label="ISS Orbit")
    plotter.add_mesh(marker,color="red")
    plotter.add_axes()
    plotter.show()