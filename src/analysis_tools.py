# -*- coding: utf-8 -*-
"""
Created on Fri Aug 19 10:13:05 2022

@author: 03081268
"""
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import matplotlib.cm as cm
import seaborn as sns
import pandas as pd
import numpy as np
from scipy.stats import spearmanr, pearsonr

from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA


def cluster_stats(data, icol, header=None):

    # ---visualize
    #ro=3; co=3
    #fig, ax = plt.subplots(ro,co, figsize=(14,14))

    n = 0; m = 0

    cols = data.columns
    a = data.groupby(icol, as_index=True)[cols[0]].describe()
    a.insert(1,'rel_count', None)
    
    rel_count = []

    for c in np.unique(data['cluster_id']):
        #print(c)
        b = a.loc[(c, slice(None)), :]

        r = b['count'] / sum(b['count'])
        b['rel_count'] = r
        
        rel_count.extend(r)  
        
        b.reset_index(inplace=True)
        
        #sns.barplot(x=index_cols[0], y='rel_count', hue=index_cols[1], data=b, ax=ax[n,m])
        #ax[n,m].set_title(c)
        
        m +=1
        
        #if m >= ax.shape[1]:
        #    n +=1
        #    m = 0
            
    a['rel_count'] = rel_count
     
    return a

def corrplot(data, ax=None, title='', method='pearson', significance_level=None):
    """
    Plot correlation matrix using sns.heatmap
    Parameters
    ----------
    data : pd.dataframe
    ax - axis
    title - title str
    method - 'pearson', 'kendall', 'spearman'
    
    Returns
    -------
    ax : figure axis

    """
    title = title + ' / ' + method
    if ax is None:
        fig, ax = plt.subplots(1, figsize=(14, 14)) 
        
    corr = data.corr(method=method)
    
    mask = np.zeros_like(corr, dtype=bool)
    mask[np.triu_indices_from(mask)] = True
    corr[mask] = np.NaN
    
    # plot only significant correlations
    if significance_level is not None:
        
        rlim = correlation_threshold(len(data), p=significance_level, rep=1000, method=method)
        print('Significance level for r (p<%.3f) is %.2f' % (significance_level, rlim))
        # set non-significant to NaN
        corr[np.abs(corr) < rlim] = np.NaN
    
    sns.heatmap(corr, ax=ax, annot=True, cmap='coolwarm', cbar=False)
    ax.set_title(title)
    
    return ax, corr

def correlation_threshold(nsamples, p, rep=1000, method='pearson'):
    """
    what is significant correlation coefficient if nsamples are drawn from normal distribution?
    Args:
        nsamples
        p - p-value
    """
    
    mu, sigma = 0, 0.1 # mean and standard deviation
    
    rr = np.ones((rep, 1))*np.NaN
                  
    for j in range(rep):
        x = np.random.normal(mu, sigma, nsamples)
        y = np.random.normal(mu, sigma, nsamples)
        
        if method=='pearson':
            r = pearsonr(x,y)
        if method == 'spearmanr':
            r = spearmanr(x, y)
        rr[j] = r.correlation
    
    # print(np.mean(rr), np.quantile(rr, [p, 1-p]))
    rlim = np.mean(np.abs(np.quantile(rr, [p, 1-p])))

    return rlim