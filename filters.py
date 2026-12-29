import numpy as np
from sgp4 import omm

def plane_angle(i1,raan1,i2,raan2):
    i1,raan1,i2,raan2=np.radians([i1,raan1,i2,raan2])
    cos_theta=(np.cos(i1)*np.cos(i2)+np.sin(i1)*np.sin(i2)*np.cos(raan1-raan2))
    cos_theta=np.clip(cos_theta,-1,1)
    