import compute
from datetime import datetime,timezone
import sqlite3 as sql
import numpy as np
start=datetime.now(timezone.utc)
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position=compute.trajectory_bulk(3601,"seconds",start)
iss_position=position[25544]
position.pop(25544)
datas={}

for norad_id,sat_position in position.items():
    clo=compute.closest_approach(iss_position,sat_position)
    np.isfinite(clo)
    datas[norad_id]=clo
closest_id=min(datas,key=datas.get)
print(closest_id)
print(datas[closest_id])