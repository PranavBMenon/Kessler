# Kessler – Satellite Tracker

Kessler is a Satellite tracking software which uses the Celestrack API and SGP4 to track satellites

## Features

- **Satellite Tracking:** Track satellites using their NORAD Catalog ID.
- **Orbital Propagation:** Uses the SGP4 propagation model to calculate satellite positions.
- **Live Simulation:** Animates satellite movement along its predicted orbit.
- **3D Earth Visualisation:** Displays a textured Earth using PyVista.
- **Simulation Speed Control:** Supports multiple simulation speeds:
  - 1x (real time)
  - 10x
  - 60x
  - 300x
  - 1000x
- **Orbital Trajectory:** Displays the predicted orbital path and periodically refreshes it.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| PyVista | 3D visualisation |
| PyVistaQt | Embedding the 3D visualisation in the GUI |
| PyQt5 | Desktop GUI |
| SGP4 | Orbital propagation |
| NumPy | Numerical computations |
| Requests | Retrieving orbital data |
| CelesTrak | Orbital element data source |

## Data Source

Kessler retrieves General Perturbations (GP) orbital element data from [CelesTrak](https://celestrak.org/).

Data is requested in **Orbit Mean-Elements Message (OMM)** JSON format using the satellite's NORAD Catalog ID.

The retrieved orbital elements are passed to the SGP4 model to calculate satellite positions at specified timestamps.

## How It Works

The application follows this pipeline:

1. **Data Acquisition:** Retrieves OMM orbital elements from CelesTrak.
2. **Caching:** Saves the retrieved data locally and reuses it for up to two hours.
3. **Satellite Initialisation:** Loads the orbital elements into an SGP4 satellite object.
4. **Orbit Propagation:** Calculates satellite position and velocity at a given time.
5. **Visualisation:** Renders the Earth, predicted orbit and satellite marker in a 3D environment.
6. **Simulation:** Advances the simulation clock according to the selected speed and updates the satellite's position.

## Installation

### Prerequisites

- Python 3.10 or later (Python 3.11 recommended)
- pip

### Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Kessler.git
cd Kessler
```

### Install dependencies

```bash
pip install numpy requests pyvista pyvistaqt PyQt5 sgp4
```

### Run the application

```bash
python main.py
```

Replace `main.py` with the name of the application entry-point file if different.

## Usage

1. Launch Kessler.
2. Enter a satellite's NORAD Catalog ID.
3. Press **Track** to retrieve its orbital elements.
4. View its predicted trajectory and current simulated position.
5. Change the simulation speed using the speed selector.

Example NORAD IDs:

| Satellite | NORAD ID |
|---|---:|
| International Space Station (ISS) | 25544 |
| Hubble Space Telescope | 20580 |
| AstroSat | 40930 |
| Cartosat-3 | 44804 |

## Project Structure

```text
Kessler/
│
├── Images/
│   └── bluemarble-2048.png
│   └── Screenshot%202026-12-19%20193803.jpg
│   └── Screenshot%202026-12-19%20193840.jpg
│
├── main.py
├── data_aquisition.py
├── requirements.txt
└── README.md
```

The application also creates a local cache directory under:

```text
%LOCALAPPDATA%/KesslerTracker/cache/
```
## Screenshots

### Main Interface
![Kessler Main Interface](Images/Screenshot%202026-12-19%20193803.jpg)

### Orbit Visualisation
![Orbit View](Images/Screenshot%202026-12-19%20193840.jpg)


## Technical Notes

- SGP4 returns position coordinates in the TEME reference frame, measured in kilometres.
- The current Earth visualisation uses a spherical Earth model with a radius of 6371 km.
- Earth rotation is currently represented using an approximate GMST-based rotation.
- Orbital trajectories are predictions based on retrieved GP orbital elements, not continuous satellite telemetry.
- Prediction accuracy depends on the quality and age of the orbital elements.

## Disclaimer

Kessler is an experimental educational and research project. Its current orbital visualisation is intended for exploration and demonstration.I have also added the data_aquisition script which was the old script i used to get data for testing

## Acknowledgements

- [CelesTrak](https://celestrak.org/) – Orbital element data.
- [SGP4](https://pypi.org/project/sgp4/) – Satellite orbit propagation.
- [PyVista](https://pyvista.org/) – 3D visualisation.