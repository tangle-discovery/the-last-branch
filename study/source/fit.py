import numpy as np
from math import log
# Searle et al Table 5, B1-D3. Columns Re, Pr, relative sand size, Darcy measured, Nu measured
data=np.array([[88400,1.54,.00730,.0355,316.26],[155000,1.48,.00730,.0374,556.51],[251000,1.50,.00730,.0367,899.10],[270000,1.66,.00358,.0319,870.02],[320000,1.67,.00358,.0318,1051.78],[367000,1.57,.00358,.0322,1134.40],[100000,1.48,.00285,.0287,328.50],[149000,1.52,.00285,.0285,446.23],[214000,1.53,.00285,.0286,638.54]])
def fit():
 R,P,e,f,N=data.T
 def F(k):
  y=6
  for _ in range(16):y=-2*np.log10(k/3.7+2.51*y/R)
  return y**-2
 s=F(0);r=F(e);Nu=s/8*(R-1000)*P/(1+12.7*np.sqrt(s/8)*(P**(2/3)-1))
 x=np.log(r/s);y=np.log(N/Nu)
 a=x@y/(x@x)
 print('slope',a,'ratios',y/x,'f measured over Colebrook',f/r,'Nu residual',Nu*(r/s)**a/N-1)
 return a
if __name__=='__main__':fit()
