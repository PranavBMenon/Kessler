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
    clo,time=compute.closest_approach(iss_position,sat_position)
    if np.isfinite(clo):
        datas[norad_id]=(clo,time)
closest_id=min(datas,key= lambda k:datas[k][0])
print(closest_id)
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
    clo,time=compute.closest_approach(iss_position,sat_position)
    if np.isfinite(clo):
        datas[norad_id]=(clo,time)
closest_id=min(datas,key= lambda k:datas[k][0])
print(closest_id)
a,b=datas[closest_id]
print(a,b)