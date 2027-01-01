import compute
from datetime import datetime,timezone
import sqlite3 as sql
import numpy as np
start=datetime.now(timezone.utc)
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position,returned_time=compute.trajectory_bulk(60,"seconds",start)
iss_position=position[25544]
position.pop(25544)
iss_related_ids = [25544,25575,36086]
datas={}

for norad_id,sat_position in position.items():
    if norad_id in iss_related_ids:
        continue
    clo,time=compute.closest_approach(iss_position,sat_position)
    if np.isfinite(clo):
        datas[norad_id]=(clo,time)

closest_id = None
minimum_distance = float("inf")
for norad_id in datas:
    distance = datas[norad_id][0]
    if distance > 0 and distance < minimum_distance:
        minimum_distance=distance
        closest_id=norad_id
print(closest_id,datas[norad_id])
print(time)