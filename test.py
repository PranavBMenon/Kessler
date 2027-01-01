import compute
from datetime import datetime,timezone,timedelta
import sqlite3 as sql
import numpy as np
norad_id=20580
start=datetime.now(timezone.utc)
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position,returned_time=compute.trajectory_bulk(3601,"seconds",start)
iss_position=position[norad_id]
position.pop(norad_id)
#iss_related_ids = [25544,25575,36086,26400,26700,49044,68837,100057,100712,100882,101457,101527]
#datas=compute.closest_approach_bulk(position,iss_position,iss_related_ids)
#print(datas[0:10])
datas=compute.sphere_approach(position,iss_position,10)
for i in datas:
    print(i)
    new_time=start+timedelta(seconds=int(i[2]))
    adjusted_time=new_time-timedelta(seconds=2)
    velocity_target,position_target,time_arr_target=compute.trajectory(norad_id,2000,"milliseconds",adjusted_time)
    velocity,position,time_arr=compute.trajectory(i[0],2000,"milliseconds",adjusted_time)
    print(compute.closest_approach(position_target,position))

