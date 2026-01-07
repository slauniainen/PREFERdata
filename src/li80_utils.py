# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ffile = r'C:\DATA\PREFER\Apr2023\PREFER_LP80data_190423.xls'
mfile = r'C:\DATA\PREFER\Apr2023\Savo_logger_April_2023.csv'

def read_LI80_data(ffile):
    """
    ffile - filepath
    #sheet - sheet
    Returns:
        summary_data (dataframe)
        all_data (dataframe)
    """
    
    # --- Summary Data
    summary_data = pd.read_excel(ffile, sheet_name='Summary Data', header=0)
    
    t = summary_data['Date and Time'].values
    
    # rcols = ['Date and Time', 'Annotation', 'Average Above PAR', 'Average Below PAR',
    #          'Tau [Τ]', 'Leaf Area Index [LAI]', 'Leaf Distribution [Χ]',
    #          'Beam Fraction [Fb]', 'Zenith Angle','Latitude','Longitude','NOTES'
    #         ]
    
    summary_data.index = pd.DatetimeIndex(t)
    summary_data.drop(labels=['Date and Time'], axis=1, inplace=True)
    
    # --- All Data
    all_data = pd.read_excel(ffile, sheet_name='All Data', header=0)
    t = all_data['Date and Time'].values 
    all_data.index = pd.DatetimeIndex(t)
    all_data.drop(labels=['Date and Time'], axis=1, inplace=True)
    
    # --- Schedulled logging indicated by 'BLW', summary data is always next row.
    ix = np.where(all_data['Record Type'] == 'BLW')[0]
    ix +=1 
    
     
    cal_data = all_data.iloc[ix[0:-1]]
    
    all_data = all_data.iloc[max(ix)+1:]
   
    for c in ['Annotation','Zenith Angle','Latitude','Longitude']:    
        all_data[c].bfill(axis='rows', inplace=True)
   
    ix = all_data[all_data['Record Type'] == 'SUM'].index
    all_data.drop(ix, inplace=True)
    
    #--- compute mean from Segments par
    cols = all_data.columns.to_list()
    segments =  [x for x in cols if 'Segment' in x]
    
    all_data['PAR_mean'] = all_data[segments].mean(axis=1)
    #all_data['PAR_std'] = all_data[segments].std(axis=1)
    #all_data['PAR_median'] = all_data[segments].median(axis=1)
    #all_data['PAR_25th'] = all_data[segments].quantile(0.25, axis=1)
    #all_data['PAR_75th'] = all_data[segments].quantile(0.75, axis=1)
    
    
    all_data = all_data[['PAR_mean','Zenith Angle','Latitude','Longitude']]
 
    return summary_data, all_data, cal_data


def read_meteologger_data(ffile, timeoffset=1.0):
    
    dat = pd.read_csv(ffile, sep=',')
    t = dat['Timestamp'].values
    tix = pd.DatetimeIndex(t) - pd.DateOffset(hours=timeoffset)
    dat.index = tix
    dat.drop(labels=['Timestamp'], axis=1, inplace=True)

    # remove rows when sensors are not set
        
    ix = dat[dat['AirT (C)'] == 'NotYetSet'].index
    dat.drop(ix, inplace=True)

    return dat

sdat, adat, log = read_LI80_data(ffile)
met = read_meteologger_data(mfile, timeoffset=-1.0)

PAR_abo = met['PAR (umol/m2s)']
PAR_abo = PAR_abo.reindex(adat.index, method='nearest')

adat['PAR_above'] = PAR_abo.reindex(adat.index, method='nearest')

f = adat['PAR_mean'] / adat['PAR_above']

plt.figure()
plt.plot(f, 'o')
