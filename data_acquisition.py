import requests
import json
import time
import sqlite3 as sql
import pandas as pd
from io import StringIO
from datetime import datetime,timezone

Base_url="https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=CSV"
conn=sql.connect("Kessler.db")
cursor=conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS satellites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    OBJECT_NAME TEXT,
    OBJECT_ID TEXT,
    EPOCH TEXT,
    MEAN_MOTION REAL,
    ECCENTRICITY REAL,
    INCLINATION REAL,
    RA_OF_ASC_NODE REAL,
    ARG_OF_PERICENTER REAL,
    MEAN_ANOMALY REAL,
    EPHEMERIS_TYPE INTEGER,
    CLASSIFICATION_TYPE TEXT,
    NORAD_CAT_ID INTEGER,
    ELEMENT_SET_NO INTEGER,
    REV_AT_EPOCH INTEGER,
    BSTAR REAL,
    MEAN_MOTION_DOT REAL,
    MEAN_MOTION_DDOT REAL);""")
cursor.execute("CREATE TABLE IF NOT EXISTS database_metadata (id INTEGER PRIMARY KEY AUTOINCREMENT,sync_timestamp TEXT NOT NULL)")
cursor.execute("""CREATE TABLE IF NOT EXISTS latest_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    OBJECT_NAME TEXT,
    OBJECT_ID TEXT,
    EPOCH TEXT,
    MEAN_MOTION REAL,
    ECCENTRICITY REAL,
    INCLINATION REAL,
    RA_OF_ASC_NODE REAL,
    ARG_OF_PERICENTER REAL,
    MEAN_ANOMALY REAL,
    EPHEMERIS_TYPE INTEGER,
    CLASSIFICATION_TYPE TEXT,
    NORAD_CAT_ID INTEGER,
    ELEMENT_SET_NO INTEGER,
    REV_AT_EPOCH INTEGER,
    BSTAR REAL,
    MEAN_MOTION_DOT REAL,
    MEAN_MOTION_DDOT REAL);""")
conn.commit()

def get_data():
    response = requests.get(Base_url)
    if response.status_code != 200:
        print("mone sanam vaniila",response.status_code) 
        #"mone sanam vanilla" means "it has not come" in malayalam"
    else:
        data = pd.read_csv(StringIO(response.text))
        data.to_sql("satellites",con=conn,if_exists="append",index=False,chunksize=1000)
        data.to_sql("latest_data",con=conn,if_exists="delete_rows",index=False,chunksize=1000)
        time_stamp=datetime.now(timezone.utc).isoformat()
        cursor.execute("INSERT INTO database_metadata (sync_timestamp) VALUES (?)",(time_stamp,))
        conn.commit()
        print(data)

cursor.execute("SELECT MAX(sync_timestamp) FROM database_metadata")
last_sync=cursor.fetchone()[0]

if last_sync is None:
    print("No previous Data found")
    get_data()
else:
    current_stamp=datetime.now(timezone.utc)
    last_sync=datetime.fromisoformat(last_sync)
    time_diff=current_stamp-last_sync
    time_diff=time_diff.total_seconds()
    if time_diff > 7200:
        get_data()





