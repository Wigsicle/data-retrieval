import pandas as pd
import geopandas
import matplotlib.pyplot as plt
from cartopy import crs as ccrs
from geodatasets import get_path

df = pd.read_csv(r'C:\Users\thega\Desktop\PSD\data-retrieval\NASA-LANCE\modis_2000_all_countries\modis\2000\modis_2000_Thailand.csv')

df_chaingmai = df[(df['longitude'] >= 98.99) & (df['latitude'] >= 18.79)].copy()
print ('Chaing Mai subset contains %i records.' % len(df_chaingmai))
df_custom_day = df[((df['confidence'] == 'n') | (df['confidence'] == 'h')) & (df['frp'] >= 5) & (df['daynight'] == 'D')]
print ('Day time detection with normal and high confidence and frp > 5 contains %i records' %  len(df_custom_day))
df_custom_night = df[((df['confidence'] == 'n') | (df['confidence'] == 'h')) & (df['frp'] >= 5) & (df['daynight'] == 'N')]
print ('Night time detections with normal and high confidence and frp > 5 contains %i records' %  len(df_custom_night))