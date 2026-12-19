import time
from datetime import datetime, timedelta, timezone
import numpy as np
import pyvista as pv
from sgp4 import omm
from sgp4.api import Satrec, jday
import data_acquisition

RADIUS = 6371
TEXTURE_PATH = "Images/bluemarble-2048.png"
SPEED = 60
ORBIT_POINTS = 300
ORBIT_REFRESH_S = 600


def gmst_degrees(t):
    jd = 2440587.5 + t.timestamp() / 86400
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360


def sat_position(satellite, t):
    jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute,
                  t.second + t.microsecond / 1_000_000)
    error, pos, _vel = satellite.sgp4(jd, fr)
    return np.array(pos) if error == 0 else None


def orbit_points(satellite, t0, period_s):
    pts = []
    for s in np.linspace(0, period_s, ORBIT_POINTS):
        p = sat_position(satellite, t0 + timedelta(seconds=float(s)))
        pts.append(p if p is not None else (pts[-1] if pts else np.zeros(3)))
    return np.array(pts)


def build_earth(n_lat=181, n_lon=361):
    lat = np.linspace(np.pi / 2, -np.pi / 2, n_lat)
    lon = np.linspace(-np.pi, np.pi, n_lon)
    lon_grid, lat_grid = np.meshgrid(lon, lat)

    x = RADIUS * np.cos(lat_grid) * np.cos(lon_grid)
    y = RADIUS * np.cos(lat_grid) * np.sin(lon_grid)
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
    record = data_acquisition.get_record()
    satellite = Satrec()
    omm.initialize(satellite, record)
    period_s = 1440 / float(record["MEAN_MOTION"]) * 60

    start_real = time.time()
    start_sim = datetime.now(timezone.utc)

    def sim_time():
        return start_sim + timedelta(seconds=(time.time() - start_real) * SPEED)

    pts = orbit_points(satellite, start_sim, period_s)
    orbit = pv.lines_from_points(pts)

    marker = pv.Sphere(radius=150)
    marker_base = marker.points.copy()
    first = sat_position(satellite, start_sim)
    marker.points = marker_base + (first if first is not None else pts[0])

    plotter = pv.Plotter()
    plotter.set_background("black")
    earth_actor = plotter.add_mesh(
        build_earth(), texture=pv.read_texture(TEXTURE_PATH), smooth_shading=True)
    plotter.add_mesh(orbit, color="cyan", line_width=4)
    plotter.add_mesh(marker, color="red")
    clock = plotter.add_text("", position="upper_left", font_size=10)
    plotter.add_axes()

    plotter.show(interactive_update=True)

    last_refresh = start_sim
    try:
        while not getattr(plotter, "_closed", False):
            t = sim_time()

            pos = sat_position(satellite, t)
            if pos is not None:
                marker.points = marker_base + pos


            earth_actor.orientation = (0, 0, gmst_degrees(t))

            if (t - last_refresh).total_seconds() > ORBIT_REFRESH_S:
                orbit.points = orbit_points(satellite, t, period_s)
                last_refresh = t

            clock.SetText(2, t.strftime("%Y-%m-%d %H:%M:%S UTC"))

            plotter.update()
            time.sleep(0.02)
    except Exception as e:
        print(f"Loop ended: {e}")
    finally:
        plotter.close()