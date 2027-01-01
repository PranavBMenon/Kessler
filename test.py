import compute
from datetime import datetime,timezone
import sqlite3 as sql
import numpy as np
start=datetime.now(timezone.utc)
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position,returned_time=compute.trajectory_bulk(3601,"seconds",start)
iss_position=position[25544]
position.pop(25544)
iss_related_ids = [25544,25575,36086,26400,26700,49044,68837,100057,100712,100882,101457,101527]
#datas=compute.closest_approach_bulk(position,iss_position,iss_related_ids)
#print(datas[0:10])
datas=compute.sphere_approach(position,iss_position,100)
for i in datas:
    if i[0] in iss_related_ids:
        continue
    else:
        print(i)
