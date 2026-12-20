import sqlite3 as sql

conn=sql.connect("Kessler.db")
cursor=conn.cursor()

cursor.execute("SELECT * FROM satellites")
data=cursor.fetchall()
print(data)