"""Laboratory-only diagnostic;not a production hydraulic replacement.

Peters et al.(2023),doi:10.5194/hess-27-1565-2023,AppendixA1/A2,
including the Peters et al.(2021) film prediction. No cable target is read.
"""
from dataclasses import dataclass
import numpy as np

OVEN_DRY_HEAD_M=10.**4.8                 # A2,Schneider/Goss2012 convention
FILM_COEFFICIENT=1.35e-8                 # A6,m^(5/2)/s;not calibrated here
CAPILLARY_QUANTILE=.75                  # A3/A10,2023 choice

@dataclass(frozen=True)
class LabModel:
    phi:float
    adsorbed:float
    alpha:float
    n:float
    family:str='pdi'
    h0:float=OVEN_DRY_HEAD_M
    connectivity:float=.5                # Existing liquid VG-Mualem exponent

    def __post_init__(self):
        if self.family not in ['pdi','vg']:raise ValueError('Unknown family')
        if not all(np.isfinite(x) for x in [self.phi,self.adsorbed,self.alpha,self.n,self.h0,self.connectivity]):raise ValueError('Nonfinite parameter')
        if not (0.<self.phi<1. and 0.<=self.adsorbed<self.phi and self.alpha>0. and self.n>1. and self.h0>1000.):raise ValueError('Invalid physical/constitutive parameter')
        if self.family=='pdi' and not float(self.gamma(self.h0))<1.:raise ValueError('Dry endpoint numerically indistinguishable from saturation')

    @property
    def m(self):return 1.-1./self.n
    def loggamma(self,h):
        h=np.asarray(h,dtype=float)
        if not np.isfinite(h).all() or np.any(h<0.):raise ValueError('Finite nonnegative suction head in metres required')
        with np.errstate(divide='ignore'):return -self.m*np.logaddexp(0.,self.n*np.log(self.alpha*h))
    def gamma(self,h):return np.exp(self.loggamma(h))
    @property
    def ha(self):
        logg=np.log1p((1.-CAPILLARY_QUANTILE)*np.expm1(self.loggamma(self.h0)))
        return float(np.expm1(-logg/self.m)**(1./self.n)/self.alpha)
    def saturations(self,h):
        h=np.asarray(h,dtype=float);g=self.gamma(h)
        if self.family=='vg':return g,np.ones_like(g)
        if np.any(h>self.h0):raise ValueError('Outside declared oven-dry support')
        logg0=self.loggamma(self.h0)
        sc=np.exp(logg0)*np.expm1(self.loggamma(h)-logg0)/(-np.expm1(logg0))
        b=.1*np.log(10.)*(1.+2.*(-np.expm1(-(self.adsorbed/(self.phi-self.adsorbed))**2))/self.n**2)
        with np.errstate(divide='ignore'):
            snc=1.-b*np.logaddexp(0.,np.log(h/self.ha)/b)/np.log(self.h0/self.ha)
        # The published smoothed expression has a tiny negative dry-end tail.
        # Enforce its stated physical finite-dry support,never alter observations.
        snc=np.maximum(0.,snc);snc=np.where(h==self.h0,0.,snc)
        return np.maximum(0.,sc),snc
    def water(self,h):
        sc,snc=self.saturations(h)
        return (self.phi-self.adsorbed)*sc+self.adsorbed*snc
    def relative_capillary(self,h):
        logg=self.loggamma(h);sc,_=self.saturations(h)
        def primitive(logx):
            with np.errstate(divide='ignore',invalid='ignore'):
                return -np.expm1(self.m*np.log1p(-np.exp(logx/self.m)))
        if self.family=='vg':ratio=primitive(logg)
        else:
            q0=primitive(self.loggamma(self.h0));ratio=(primitive(logg)-q0)/(1.-q0)
        return np.maximum(0.,sc)**self.connectivity*np.maximum(0.,ratio)**2
    def film(self,h):
        h=np.asarray(h,dtype=float)
        if self.family=='vg':self.gamma(h);return np.zeros_like(h)
        _,snc=self.saturations(h)
        return FILM_COEFFICIENT*float(self.water(1000.))*self.ha**(-1.5)*np.exp(-1.5*(1.-snc)*np.log(self.h0/self.ha))
    def inverse(self,water):
        # Bracket physical support;no source value is clipped into the model.
        from scipy.optimize import brentq
        values=np.asarray(water,dtype=float);result=np.full(values.shape,np.nan)
        lower=float(self.water(self.h0));upper=self.phi
        for index in np.ndindex(values.shape):
            value=values[index]
            if np.isfinite(value) and lower<=value<=upper:
                result[index]=brentq(lambda h:float(self.water(h))-value,0.,self.h0,xtol=1e-10)
        return result
