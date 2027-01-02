import compute
from datetime import datetime,timezone,timedelta
import sqlite3 as sql
import numpy as np
from astropy.coordinates import TEME, ITRS, CartesianRepresentation
from astropy.time import Time
from astropy import units as u
norad_id=20580
start=datetime.now(timezone.utc)
propagation_time=3601
#velocity_iss,position_iss=compute.trajectory(25544,3601,"seconds",start)
velocity,position,returned_time=compute.trajectory_bulk(propagation_time,"seconds",start)
iss_position=position[norad_id]
position.pop(norad_id)
#iss_related_ids = [25544,25575,36086,26400,26700,49044,68837,100057,100712,100882,101457,101527]
#datas=compute.closest_approach_bulk(position,iss_position,iss_related_ids)
#print(datas[0:10])
datas=compute.sphere_approach(position,iss_position,10)
print(datas)
itrs_pos=[]
time_stamp=[]
for i in range(propagation_time):
    temp=start+timedelta(seconds=i)
    time_stamp.append(temp)
for i  in datas:
    temp_vel,temp_pos,temp_time=compute.trajectory(i[0],propagation_time,"seconds",start)
    temp_pos=np.array(temp_pos)
    teme=TEME(CartesianRepresentation(temp_pos.T*u.km),obstime=time_stamp)
    itrs = teme.transform_to(ITRS(obstime=time_stamp))
    itrs_positions = itrs.cartesian.xyz.to_value(u.km).T
    itrs_pos.append(itrs_positions)

print(itrs_pos)

    
    






"""
for i in datas:
    print(i)
    new_time=start+timedelta(seconds=int(i[2]))
    print(new_time)
    adjusted_time=new_time-timedelta(seconds=2)
    velocity_target,position_target,time_arr_target=compute.trajectory(norad_id,2000,"milliseconds",adjusted_time)
    velocity,position,time_arr=compute.trajectory(i[0],2000,"milliseconds",adjusted_time)
    print(compute.closest_approach(position_target,position))
"""

