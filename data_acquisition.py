import requests
import pandas as pd
from pathlib import Path
from datetime import datetime,timezone
from sgp4.api import Satrec,jday
from sgp4 import omm
import numpy as np
import json
import time

Base_url="https://celestrak.org/NORAD/elements/gp.php"
Norad_id= 25544
CACHE_FILE = Path(f"omm_{Norad_id}.json")
CACHE_MAX_AGE = 2 * 3600


def get_record():
    if CACHE_FILE.exists() and time.time() - CACHE_FILE.stat().st_mtime < CACHE_MAX_AGE:
        return json.loads(CACHE_FILE.read_text())[0]
    params={"CATNR":Norad_id,"FORMAT":"JSON"}
    response=requests.get(Base_url,params=params,timeout=30)

    if response.status_code != 200:
        if CACHE_FILE.exists():
            print(f"Request failed ({response.status_code}); using stale cache.")
            return json.loads(CACHE_FILE.read_text())[0]
        raise RuntimeError(
            f"CelesTrak returned {response.status_code}: {response.text[:200]}"
        )
    data = response.json()
    CACHE_FILE.write_text(json.dumps(data))
    return data[0]

def pos_timestamp():
    record = get_record()
    period = 1440 / float(record["MEAN_MOTION"])
    offsets = np.linspace(0, period, 200)
    now = datetime.now(timezone.utc)
    jd, fr = jday(now.year, now.month, now.day,now.hour, now.minute, now.second + now.microsecond / 1_000_000)
    satellite = Satrec()
    omm.initialize(satellite, record)
    x, y, z = [], [], []
    for minutes in offsets:
        error, position, _velocity = satellite.sgp4(jd, fr + minutes / 1440)
        if error == 0:
            x.append(position[0])
            y.append(position[1])
            z.append(position[2])
    return x, y, z

if __name__ == "__main__":
    x, y, z = pos_timestamp()
    print(f"Computed {len(x)} points")


