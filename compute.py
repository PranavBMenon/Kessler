from sgp4.api import Satrec,SatrecArray,jday
from sgp4 import omm
import sqlite3 as sql
from datetime import datetime,timezone,timedelta
from sgp4.conveniences import jday_datetime
import numpy as np
from astropy.time import Time
conn=sql.connect("Kessler.db")
cursor=conn.cursor()
def trajectory(Norad_id,time_period,time_period_format,start):
    time_arr=[]
    cursor.execute("SELECT * FROM satellites WHERE NORAD_CAT_ID = ? ORDER BY EPOCH DESC",(Norad_id,))
    dat_tup=cursor.fetchone()
    omm_identifiers=("id","OBJECT_NAME","OBJECT_ID","EPOCH","MEAN_MOTION","ECCENTRICITY","INCLINATION","RA_OF_ASC_NODE","ARG_OF_PERICENTER","MEAN_ANOMALY","EPHEMERIS_TYPE","CLASSIFICATION_TYPE","NORAD_CAT_ID","ELEMENT_SET_NO","REV_AT_EPOCH","BSTAR","MEAN_MOTION_DOT","MEAN_MOTION_DDOT")
    omm_data=dict(zip(omm_identifiers,dat_tup))
    omm_data.pop("id")
    satellite=Satrec()
    omm.initialize(satellite,omm_data)
    total_position=[]
    total_velocity=[]
    for i in range(time_period):
        if time_period_format == "minutes":
            target=start+timedelta(minutes=i)
        if time_period_format == "seconds":
            target=start+timedelta(seconds=i)
        if time_period_format == "milliseconds":
            target=start+timedelta(milliseconds=i)
        jd,fr=jday_datetime(target)
        error,position,velocity=satellite.sgp4(jd,fr)
        if error == 0:
            time_arr.append(target)
            total_position.append(position)
            total_velocity.append(velocity)
    return total_velocity,total_position,time_arr

def closest_approach(position_A,position_B):
    position_A = np.array(position_A)
    position_B = np.array(position_B)
    relative_position = position_A - position_B
    distances = np.linalg.norm(relative_position,axis=1)    #finds the magnitude of the shortest distace vector
    closest_idex=np.argmin(distances)
    minimum_distance = distances[closest_idex]
    return minimum_distance,closest_idex


def closest_approach_bulk(position,target_sat_pos,iss_related_ids):
    datas=[]
    for norad_id,sat_position in position.items():
        if norad_id in iss_related_ids:
            continue
        clo,index_time=closest_approach(target_sat_pos,sat_position)
        if np.isfinite(clo):
            sat_data=(norad_id,clo,index_time)
            datas.append(sat_data)
    sorted_data=sorted(datas,key=lambda x:x[1])
    return sorted_data

def sphere_approach(position,target_sat_pos,radius):
    datas=[]
    for norad_id,sat_position in position.items():
        clo,index_time=closest_approach(target_sat_pos,sat_position)
        if clo <= radius:
            sat_data=(norad_id,clo,index_time)
            datas.append(sat_data)
    sorted_data=sorted(datas,key=lambda x:x[1])
    return sorted_data

def trajectory_bulk(time_period,time_period_format,start):
    time_arr=[]
    satellites=[]
    cursor.execute("SELECT * FROM latest_data ORDER BY id")
    data=cursor.fetchall()
    cursor.execute("SELECT NORAD_CAT_ID FROM latest_data ORDER BY id")
    norad_ids = [row[0] for row in cursor.fetchall()]
    omm_identifiers=("id","OBJECT_NAME","OBJECT_ID","EPOCH","MEAN_MOTION","ECCENTRICITY","INCLINATION","RA_OF_ASC_NODE","ARG_OF_PERICENTER","MEAN_ANOMALY","EPHEMERIS_TYPE","CLASSIFICATION_TYPE","NORAD_CAT_ID","ELEMENT_SET_NO","REV_AT_EPOCH","BSTAR","MEAN_MOTION_DOT","MEAN_MOTION_DDOT")
    for i in data:
        i=list(i)
        omm_data=dict(zip(omm_identifiers,i))
        omm_data.pop("id")
        sat=Satrec()
        omm.initialize(sat,omm_data)
        satellites.append(sat)
    sat_array=SatrecArray(satellites)
    jd=[]
    fr=[]
    for i in range(time_period):
            if time_period_format == "minutes":
                target=start+timedelta(minutes=i)
                time_arr.append(target)
            if time_period_format == "seconds":
                target=start+timedelta(seconds=i)
                time_arr.append(target)
            if time_period_format == "milliseconds":
                target=start+timedelta(milliseconds=i)
                time_arr.append(target)
            jd1,fr1=jday_datetime(target)
            jd.append(jd1)
            fr.append(fr1)
    jd=np.array(jd)
    fr=np.array(fr)
    error,position,velocity=sat_array.sgp4(jd,fr)
    position_dict=dict(zip(norad_ids,position))
    velocity_dict=dict(zip(norad_ids,velocity))
    return velocity_dict,position_dict,time_arr

    


