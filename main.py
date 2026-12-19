import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pyvista as pv
import requests
from PyQt5 import QtCore, QtWidgets
from pyvistaqt import QtInteractor
from sgp4 import omm
from sgp4.api import Satrec, jday

def resource_path(rel):
    base = getattr(sys, "_MEIPASS", Path(__file__).parent)
    return str(Path(base) / rel)


def app_data_dir():
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    d = Path(base) / "KesslerTracker" / "cache"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except OSError:
        return None
    return d


TEXTURE_PATH = resource_path("Images/bluemarble-2048.png")
CACHE_DIR = app_data_dir()

RADIUS = 6371
URL = "https://celestrak.org/NORAD/elements/gp.php"
CACHE_MAX_AGE = 2 * 3600
ORBIT_POINTS = 300
ORBIT_REFRESH_S = 600
FRAME_MS = 33
SPEEDS = [("1x (real time)", 1), ("10x", 10), ("60x", 60), ("300x", 300), ("1000x", 1000)]

_mem_cache = {}


def get_record(norad_id):
    hit = _mem_cache.get(norad_id)
    if hit and time.time() - hit[0] < CACHE_MAX_AGE:
        return hit[1]

    cache = CACHE_DIR / f"omm_{norad_id}.json" if CACHE_DIR else None

    def read_disk():
        try:
            return json.loads(cache.read_text())[0]
        except (OSError, ValueError, IndexError):
            return None

    if cache and cache.exists() and time.time() - cache.stat().st_mtime < CACHE_MAX_AGE:
        rec = read_disk()
        if rec:
            _mem_cache[norad_id] = (time.time(), rec)
            return rec

    def stale_or(msg):
        rec = read_disk() if cache and cache.exists() else (hit[1] if hit else None)
        if rec:
            return rec
        raise RuntimeError(msg)

    try:
        r = requests.get(URL, params={"CATNR": norad_id, "FORMAT": "JSON"},
                         headers={"User-Agent": "kessler-project/0.1"}, timeout=30)
    except requests.RequestException as e:
        return stale_or(f"Network error: {e}")
    if r.status_code != 200:
        return stale_or(f"CelesTrak returned HTTP {r.status_code}")
    try:
        data = r.json()
    except ValueError:
        data = None
    if not data:
        raise RuntimeError(f"No data found for NORAD ID {norad_id}")

    if cache:
        try:
            cache.write_text(json.dumps(data))
        except OSError:
            pass
    _mem_cache[norad_id] = (time.time(), data[0])
    return data[0]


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
    grid = pv.StructuredGrid(
        RADIUS * np.cos(lat_grid) * np.cos(lon_grid),
        RADIUS * np.cos(lat_grid) * np.sin(lon_grid),
        RADIUS * np.sin(lat_grid),
    )
    u = (lon_grid + np.pi) / (2 * np.pi)
    v = (lat_grid + np.pi / 2) / np.pi
    uv = np.column_stack([u.ravel(order="F"), v.ravel(order="F")])
    try:
        grid.active_texture_coordinates = uv
    except AttributeError:
        grid.t_coords = uv
    return grid

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kessler - Satellite Tracker")
        self.resize(1200, 800)

        self.id_input = QtWidgets.QLineEdit("25544")
        self.id_input.setPlaceholderText("NORAD ID, e.g. 25544")
        self.id_input.setMaximumWidth(180)
        self.track_btn = QtWidgets.QPushButton("Track")
        self.speed_box = QtWidgets.QComboBox()
        for label, _ in SPEEDS:
            self.speed_box.addItem(label)
        self.status = QtWidgets.QLabel("Enter a NORAD ID and press Track.")

        bar = QtWidgets.QHBoxLayout()
        bar.addWidget(QtWidgets.QLabel("NORAD ID:"))
        bar.addWidget(self.id_input)
        bar.addWidget(self.track_btn)
        bar.addWidget(QtWidgets.QLabel("Speed:"))
        bar.addWidget(self.speed_box)
        bar.addWidget(self.status, stretch=1)


        self.plotter = QtInteractor(self)
        self.plotter.set_background("black")

        central = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(central)
        layout.addLayout(bar)
        layout.addWidget(self.plotter.interactor, stretch=1)
        self.setCentralWidget(central)

        self.earth_actor = self.plotter.add_mesh(
            build_earth(), texture=pv.read_texture(TEXTURE_PATH), smooth_shading=True)
        self.orbit = pv.lines_from_points(np.zeros((ORBIT_POINTS, 3)) + [RADIUS, 0, 0])
        self.orbit_actor = self.plotter.add_mesh(self.orbit, color="cyan", line_width=3)
        self.marker = pv.Sphere(radius=1, theta_resolution=24, phi_resolution=24)
        self.marker_unit = self.marker.points.copy()
        self.marker_actor = self.plotter.add_mesh(self.marker, color="red")
        self.orbit_actor.SetVisibility(False)
        self.marker_actor.SetVisibility(False)
        self.plotter.add_axes()


        self.sat = None
        self.period_s = 0.0
        self.marker_r = 150.0
        self.sim_t = datetime.now(timezone.utc)
        self.last_real = time.time()
        self.last_refresh = self.sim_t
        self.speed = 1

        self.track_btn.clicked.connect(self.load_satellite)
        self.id_input.returnPressed.connect(self.load_satellite)
        self.speed_box.currentIndexChanged.connect(
            lambda i: setattr(self, "speed", SPEEDS[i][1]))

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(FRAME_MS)

    def load_satellite(self):
        text = self.id_input.text().strip()
        if not text.isdigit():
            self.status.setText("NORAD ID must be a number.")
            return
        self.status.setText("Fetching...")
        QtWidgets.QApplication.processEvents()
        try:
            record = get_record(text)
            sat = Satrec()
            omm.initialize(sat, record)
        except Exception as e:
            self.status.setText(f"Error: {e}")
            return

        self.sat = sat
        self.period_s = 1440 / float(record["MEAN_MOTION"]) * 60
        self.sim_t = datetime.now(timezone.utc)
        self.last_real = time.time()
        self.last_refresh = self.sim_t

        pts = orbit_points(sat, self.sim_t, self.period_s)
        self.orbit.points = pts
        self.marker_r = max(150.0, 0.02 * float(np.max(np.linalg.norm(pts, axis=1))))
        self.orbit_actor.SetVisibility(True)
        self.marker_actor.SetVisibility(True)
        self.plotter.reset_camera()

        name = record.get("OBJECT_NAME", "?")
        self.status.setText(f"{name}  |  NORAD {text}  |  period {self.period_s / 60:.1f} min")

    def tick(self):
        now = time.time()
        dt = now - self.last_real
        self.last_real = now
        self.sim_t += timedelta(seconds=dt * self.speed)

        self.earth_actor.orientation = (0, 0, gmst_degrees(self.sim_t))

        if self.sat is not None:
            pos = sat_position(self.sat, self.sim_t)
            if pos is not None:
                self.marker.points = self.marker_unit * self.marker_r + pos
            if (self.sim_t - self.last_refresh).total_seconds() > ORBIT_REFRESH_S:
                self.orbit.points = orbit_points(self.sat, self.sim_t, self.period_s)
                self.last_refresh = self.sim_t
            self.plotter.add_text(
                self.sim_t.strftime("%Y-%m-%d %H:%M:%S UTC"),
                position="upper_left", font_size=10, name="clock")
        self.plotter.render()

    def closeEvent(self, event):
        self.timer.stop()
        self.plotter.close()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())