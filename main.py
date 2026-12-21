from sgp4.api import Satrec,jday
from sgp4 import omm
import sqlite3 as sql
from datetime import datetime,timezone
from sgp4.conveniences import jday_datetime
conn=sql.connect("Kessler.db")
cursor=conn.cursor()
Norad_id=25544
cursor.execute("SELECT OBJECT_NAME,EPOCH,MEAN_MOTION,ECCENTRICITY,INCLINATION,RA_OF_ASC_NODE,ARG_OF_PERICENTER,MEAN_ANOMALY,BSTAR,MEAN_MOTION_DOT,MEAN_MOTION_DDOT FROM satellites WHERE NORAD_CAT_ID = ?",(Norad_id,))
dat_tup=cursor.fetchone()
omm_identifiers=("OBJECT_NAME","EPOCH","MEAN_MOTION","ECCENTRICITY","INCLINATION","RA_OF_ASC_NODE","ARG_OF_PERICENTER","MEAN_ANOMALY","BSTAR","MEAN_MOTION_DOT","MEAN_MOTION_DDOT")
omm_data=dict(zip(omm_identifiers,dat_tup))
print(omm_data)
satellite=Satrec()
omm.initialize(satellite,omm_data)
now=datetime.now(timezone.utc)
jd,fr=jday_datetime(now)
error,position,velocity=satellite.sgp4(jd,fr)
print(error,position,velocity)
