# -*- coding: utf-8 -*-
"""
Created on Fri Aug 19 10:13:05 2022

@author: 03081268
"""
import numpy as np
from scipy.stats import spearmanr

def correlation_threshold(nsamples, p, rep=1000):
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
            
        r = spearmanr(x, y)
        rr[j] = r.correlation
    
    print(np.mean(rr), np.quantile(rr, [p, 1-p]))
    return rr
    