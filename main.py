import requests
import pandas as pd
import pathlib as Path
from datetime import datetime,timezone
from sgp4.api import Satrec,jday

Base_url="https://celestrak.org/NORAD/elements/gp.php"
Norad_id= 25544
params={"CATNR":Norad_id,"FORMAT":"TLE"}
response=requests.get(Base_url,params=params,timeout=30)
now=datetime.now(timezone.utc)
jd,fr=jday(now.year,now.month,now.day,now.hour,now.minute,now.second+now.microsecond)
lines=response.text.strip().splitlines()
print(lines)    
s=lines[1]
t=lines[2]
satellite=Satrec.twoline2rv(s,t)
e,r,v=satellite.sgp4(jd,fr)
print(e)
print(r)
print(v)