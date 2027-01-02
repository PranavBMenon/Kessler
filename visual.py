import pyvista as pv
from pyvista import examples
import compute
from datetime import datetime,timezone,timedelta
import sqlite3 as sql
import numpy as np
from astropy.coordinates import TEME, ITRS, CartesianRepresentation
from astropy.time import Time
from astropy import units as u

"""Parameters"""
norad_id=20580
start=datetime.now(timezone.utc)
propagation_time=3601

time_stamp=[]
for i in range(propagation_time):
    temp=start+timedelta(seconds=i)
    time_stamp.append(temp)

"""propagation"""
velocity,position,returned_time=compute.trajectory_bulk(propagation_time,"seconds",start)
target_position=position[norad_id]
target_teme=TEME(CartesianRepresentation(np.array(target_position).T*u.km),obstime=time_stamp)
target_itrs = target_teme.transform_to(ITRS(obstime=time_stamp))
target_itrs = target_itrs.cartesian.xyz.to_value(u.km).T

position.pop(norad_id)
datas=compute.sphere_approach(position,target_position,10)

itrs_pos=[]
for i  in datas:
    print(i)
    temp_pos=position[i[0]]
    temp_pos=np.array(temp_pos)
    teme=TEME(CartesianRepresentation(temp_pos.T*u.km),obstime=time_stamp)
    itrs = teme.transform_to(ITRS(obstime=time_stamp))
    itrs_positions = itrs.cartesian.xyz.to_value(u.km).T
    itrs_pos.append(itrs_positions)



earth = examples.load_globe()
earth.scale(6371.0 / earth.bounds[5], inplace=True)
texture=examples.load_globe_texture()
target_orbit=pv.Spline(target_itrs, len(target_itrs))
plt = pv.Plotter()
plt.add_mesh(earth,texture=texture,smooth_shading=True)
plt.add_mesh(target_orbit,color="cyan",line_width=3)
plt.add_axes()
plt.show()
