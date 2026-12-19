import requests
import pandas as pd
import pathlib as Path
from datetime import datetime,timezone
from sgp4.api import Satrec,jday
from sgp4 import omm
import json
Base_url="https://celestrak.org/NORAD/elements/gp.php"
Norad_id= 25544
params={"CATNR":Norad_id,"FORMAT":"JSON"}
response=requests.get(Base_url,params=params,timeout=30)
now=datetime.now(timezone.utc)
jd,fr=jday(now.year,now.month,now.day,now.hour,now.minute,now.second+now.microsecond/1_000_000)
record=response.json()
print(record[0])
satellite=Satrec()
omm.initialize(satellite,record[0])
error, position, velocity = satellite.sgp4(jd, fr)
print(error,position,velocity)