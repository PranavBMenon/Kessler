import data_acquisition
import plotly.graph_objects as go
from PIL import Image
import numpy as np

def textured_earth():
    radius=6371
    img=Image.open("Images/bluemarble-2048.png").convert("RGB")
    n_lat=91
    n_lon=181
    img=img.resize((n_lat,n_lon))
    pixels=np.array(img)
    lat=np.linspace(np.pi/2,-np.pi/2,n_lat)
    lon=np.linspace(-np.pi,np.pi,n_lon)
    lon_grid,lat_grid = np.meshgrid(lon,lat)
    x=radius*np.cos(lat_grid)*np.cos(lon_grid)
    y=radius*np.cos(lat_grid)*np.sin(lon_grid)
    z=radius*np.sin(lat_grid)
    vertex_colour=[f"rgb({r},{g},{b})" for r,g,b in pixels.reshape(-1,3)]
    i,j,k=[],[],[]
    for row in range(n_lat-1):
        for col in range(n_lon-1):
            a = row * n_lon + col
            b = a + 1
            c = a + n_lon
            d = c + 1
            i.extend([a, b])
            j.extend([b, d])
            k.extend([c, c])
            i.append(b)
            j.append(d)
            k.append(c)
    return go.Mesh3d(x=x.flatten(),y=y.flatten(),z=z.flatten(),i=i,j=j,k=k,vertexcolor=vertex_colour,name="Earth",flatshading=False,showscale=False)   

x,y,z=data_acquisition.pos_timestamp()
fig=go.Figure()
fig.add_trace(textured_earth())
fig.add_trace(go.Scatter3d(x=x,y=y,z=z,mode="lines",name="ISS Orbit",line=dict(color="cyan",width=5)))
fig.update_layout(title="Kessler Orbital Trajectory",scene=dict(xaxis_title="X(km)",yaxis_title="Y(km)",zaxis_title="Z(km)",aspectmode="data"),template="plotly_dark")
fig.show()
