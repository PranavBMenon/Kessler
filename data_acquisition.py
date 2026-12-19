import requests
import pandas as pd
import pathlib as Path
from datetime import datetime,timezone
from sgp4.api import Satrec,jday
from sgp4 import omm
import numpy as np
import json

Base_url="https://celestrak.org/NORAD/elements/gp.php"
Norad_id= 25544


def omm_data():
    params={"CATNR":Norad_id,"FORMAT":"JSON"}
    response=requests.get(Base_url,params=params,timeout=30)
    print(response)
    now=datetime.now(timezone.utc)
    jd,fr=jday(now.year,now.month,now.day,now.hour,now.minute,now.second+now.microsecond/1_000_000)
    record=response.json()
    print(record)
    mean_motion=float(record[0]["MEAN_MOTION"])
    period=1440/mean_motion
    times=np.linspace(0,period,200)
    return times,jd,fr

def pos_timestamp():
    x = []
    y = []
    z = []
    time_stamps,jd,fr=omm_data()
    params={"CATNR":Norad_id,"FORMAT":"JSON"}
    response=requests.get(Base_url,params=params,timeout=30)
    record=response.json()
    satellite=Satrec()
    omm.initialize(satellite,record[0])
    for minutes in time_stamps:
        jd_future=jd
        fr_future= fr +  minutes/1440
        error, position, velocity = satellite.sgp4(jd_future, fr_future)
        if error == 0:
            x.append(position[0])
            y.append(position[1])
            z.append(position[2])
    return x,y,z
pos_timestamp()