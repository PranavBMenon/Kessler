import compute
from datetime import datetime,timezone
import sqlite3 as sql

start=datetime.now(timezone.utc)
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position=compute.trajectory_bulk(3601,"seconds",start)
iss_position=position[25544]
position.pop(25544)
datas={}
for i in position:
    clo=compute.closest_approach(iss_position,i)
    datas[i]=clo
print(min(datas,key=datas.get))
print(datas[min(datas,key=datas.get)])