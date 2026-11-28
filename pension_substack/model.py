import numpy as np, pandas as pd
from pathlib import Path
P=Path(__file__).parent
M=611.85
n=np.array([1688187,2894224,2842180,2740844,2128910,1616775,1048541,492679,252237,151236,450067])
a=np.array([6197,26034,43028,57772,57195,52799,40449,22007,12796,8595,37259])*1e6
# annual amounts / 13 = 13-payment equivalent; rescale by minimum ratio 2024->2026
p=a/n/13*M/598.61
w=n/n.sum()
pi=.02; target=14.; private=.5; retention=.6; renewal=.04
# Horizons unchanged. Tighter cumulative limits preserve the former maximum caps.
settings={'Gradual':(20,.35,.54,1.),'Balanced':(15,.41,.55,1.),'Accelerated':(10,.42,.57,1.)}
# cap = maximum loss as fraction of entry pension; excess_cap = maximum loss as fraction of entry amount above two minima.
# Last parameter controls the timing of gap closure for Gradual and Balanced. Accelerated uses a separately calibrated smooth path.
blocks=['0–2×','2–3×','3–4×','4–5×','>5×']
q=np.array([1,.75,.5,.25,0.]) # share of inflation recognised, marginal
shape=np.array([0,1,1,1,1.]) # additional nominal reduction on the unprotected portion, after progressive indexation

def parts(x):
 x=np.asarray(x);return np.stack([np.minimum(x,2*M),np.clip(x-2*M,0,M),np.clip(x-3*M,0,M),np.clip(x-4*M,0,M),np.maximum(x-5*M,0)],axis=-1)
def loss_floor(initial,cap,excess_cap=1):
 initial=np.asarray(initial);return np.maximum(initial*(1-cap),initial-excess_cap*np.maximum(initial-2*M,0))
def update(x,r,initial=None,cap=1,excess_cap=1):
 z=parts(x)@(1+np.array(r));return np.maximum(z,loss_floor(initial,cap,excess_cap)) if initial is not None else z
assert np.allclose(parts(p).sum(axis=1),p)
assert np.isclose(update(10*M,[.02,.018,.01,0,-.1]),5854.1808)
def real_rates(recovery,cut,inflation=pi):
 return (1+inflation*np.asarray(recovery))*(1-np.asarray(cut))/(1+inflation)-1
base_r=real_rates([1,1,1,.9,.75],np.zeros(5))
years=np.arange(2026,2047)
base=np.interp(years,[2026,2027,2028,2029,2041,2044,2050],[15.2,15.4,15.5,15.5,17.1,17.1,16.2])
gdp=np.array([2315*(1.027)**(y-2026) for y in years]); d0=np.interp(years,[2026,2027,2028,2029],[2.9,2.8,2.5,2.1]);d0[years>2029]=2.1+base[years>2029]-15.5

def run(r,cap,turn=renewal,inflation=pi,excess_cap=1):
 # All stocks and brackets expressed in constant 2026 euros. Entrants receive reference income.
 br=real_rates([1,1,1,.9,.75],np.zeros(5),inflation)
 B=[p.copy()]; R=[p.copy()]; W=[1.]; out=[1.]
 for j,y in enumerate(years[1:]):
  rr=r[min(j,len(r)-1)] if np.ndim(r)==2 else r
  B=[update(x,br) for x in B];R=[update(x,rr,p,cap,excess_cap) for x in R]; W=[v*(1-turn) for v in W]; B.append(p.copy());R.append(p.copy());W.append(turn)
  out.append(sum(v*(x@w) for v,x in zip(W,R))/sum(v*(x@w) for v,x in zip(W,B)))
 return np.array(out)
def endpoint(N,r,cap,turn=renewal,inflation=pi,excess_cap=1):return base[N]*run(r,cap,turn,inflation,excess_cap)[N]+private

def calibrate(N,cap,excess_cap,exponent):
 # Annual calibration against an explicitly selected gap-closure path, with cumulative limits.
 # Both old and newly awarded cohorts face the same annual marginal rules; entrants join after that year's adjustment.
 phase=np.arange(1,N+1)[:,None]/N
 rec=np.array([1,1,1,.9,.75])*(1-phase)+q*phase
 B=p[None,:];R=B.copy();W=np.array([1.]);cuts=[];out=[]
 for j in range(N):
  B=np.vstack((update(B,base_r),p));W=np.r_[W*(1-renewal),renewal]
  desired=base[j+1]+private-(base[j+1]+private-target)*((j+1)/N)**exponent
  def evaluate(k):
   rr=real_rates(rec[j],shape*k); rn=np.vstack((update(R,rr,p,cap,excess_cap),p));return base[j+1]*(W@(rn@w))/(W@(B@w))+private,rn
  if evaluate(0)[0]<=desired:k=0.
  elif evaluate(1)[0]>=desired:k=1.
  else:
   lo,hi=0.,1.
   for _ in range(42):
    mid=(lo+hi)/2
    if evaluate(mid)[0]>desired:lo=mid
    else:hi=mid
   k=hi
  actual,R=evaluate(k);out.append(actual);cuts.append(shape*k)
 cuts=np.array(cuts)
 if abs(out[-1]-target)>1e-7:raise ValueError('Target infeasible under chosen schedule/caps')
 return rec,cuts,real_rates(rec,cuts)
# Accelerated schedule: calibrated against a smoother aggregate path while preserving
# the 14% endpoint, protected floor, and ordered final real losses. Fixed coefficients
# make the published scenario reproducible without an optimizer dependency.
accelerated_cuts=np.c_[np.zeros(10), np.array([[0.05077286798022074, 0.050761485105579665, 0.12952747070057277, 0.16604318948187743], [0.05443854621894955, 0.05257949675804889, 0.11505969671750753, 0.11923865481107175], [0.053540157473095075, 0.05695946505126194, 0.08028418969969367, 0.06475942942491691], [0.0851530154636863, 0.08563705790406519, 0.07083635553550031, 0.02509928928927758], [0.08454071377345167, 0.0991172322748902, 0.06942154265782792, 0.0], [0.07876254621999881, 0.10017070199905814, 0.0710718844526687, 9.739887745339942e-17], [0.08167391311009498, 0.0780737094555445, 0.07135642985776865, 2.046095655384559e-16], [0.08654322915297416, 0.033139171689652164, 0.07861973728738544, 2.593210743950695e-16], [0.08728788825932729, 0.0019013743881081298, 0.08016817846537187, 2.5844960284314134e-16], [0.08074608046293902, 0.0, 0.05987324130596428, 6.418271662858907e-16]])]

def accelerated_policy():
 phase=np.arange(1,11)[:,None]/10
 rec=np.array([1,1,1,.9,.75])*(1-phase)+q*phase
 return rec,accelerated_cuts,real_rates(rec,accelerated_cuts)

rates={}; policies={}; feasibility=[]; schedule=[]
for name,(N,cap,excess_cap,exponent) in settings.items():
 rec,cuts,r=accelerated_policy() if name=="Accelerated" else calibrate(N,cap,excess_cap,exponent);rates[name]=(N,r,cap,excess_cap);policies[name]=(rec,cuts)
 feasibility.append([name,N,endpoint(N,real_rates(q,np.zeros(5)),cap,excess_cap=excess_cap),endpoint(N,real_rates([1,0,0,0,0],np.zeros(5)),cap,excess_cap=excess_cap),endpoint(N,[0,0,-1,-1,-1],cap,excess_cap=excess_cap),endpoint(N,r,cap,excess_cap=excess_cap),cuts.max()])
 for j in range(N):
  for b,qr,c,rr in zip(blocks,rec[j],cuts[j],r[j]):schedule.append([name,N,2027+j,b,qr*100,c*100,((1+pi*qr)*(1-c)-1)*100,rr*100,cap*100,excess_cap*100])
pd.DataFrame(schedule,columns=['scenario','years','year','marginal_block','inflation_recognised_pct','additional_nominal_cut_pct','net_nominal_change_pct','net_real_change_pct','lifetime_real_loss_cap_pct','lifetime_loss_cap_on_initial_excess_pct']).to_csv(P/'policy_schedule.csv',index=False)
F=pd.DataFrame(feasibility,columns=['scenario','years','indexation_only_pct','freeze_above_2x_pct','extreme_3x_floor_lower_bound_pct','calibrated_pct','max_annual_additional_nominal_cut_pct_fraction']);F.to_csv(P/'feasibility.csv',index=False)
rows=[]; indiv=[]; history=[]
for name,(N,r,cap,excess_cap) in rates.items():
 ratio=run(r,cap,excess_cap=excess_cap); pub=base*ratio; sav=base-pub
 for j in range(N+1):
  rows.append([name,years[j],gdp[j],base[j],pub[j],pub[j]+private,sav[j]*gdp[j]/100,retention*sav[j]*gdp[j]/100,d0[j],d0[j]-retention*sav[j],sav[j]*gdp[j]/100/(1+pi)**j,retention*sav[j]*gdp[j]/100/(1+pi)**j])
 for initial in [500,1000,1800,2000,2500,4000,6000,10000]:
  x=initial; b=initial
  history.append([name,initial,2026,x,x,b,b])
  for j in range(1,N+1):
   x=update(x,r[j-1],initial,cap,excess_cap); b=update(b,base_r); history.append([name,initial,2026+j,x,x*(1+pi)**j,b,b*(1+pi)**j])
  indiv.append([name,initial,x,(1-x/initial)*100,x*(1+pi)**N,(x*(1+pi)**N/initial-1)*100,b,b*(1+pi)**N,100*(1-x/b)])
D=pd.DataFrame(rows,columns=['scenario','year','gdp_bn','baseline_public_pct','reform_public_pct','combined_proxy_pct','gross_saving_bn','net_saving_bn','baseline_deficit_pct','reform_deficit_pct','gross_saving_2026_eur_bn','net_saving_2026_eur_bn']); D.to_csv(P/'annual_results.csv',index=False)
I=pd.DataFrame(indiv,columns=['scenario','initial_monthly','final_real_monthly','real_loss_pct','final_nominal_monthly','nominal_change_pct','ordinary_final_real_monthly','ordinary_final_nominal_monthly','loss_vs_ordinary_pct']);I.to_csv(P/'individual_results.csv',index=False)
pd.DataFrame(history,columns=['scenario','initial_monthly','year','real_monthly','nominal_monthly','ordinary_real_monthly','ordinary_nominal_monthly']).to_csv(P/'individual_annual.csv',index=False)
S=pd.DataFrame({'beneficiaries':n,'annual_amount_eur':a,'monthly_2026_equivalent':p}); S.to_csv(P/'inps_2024_grouped.csv',index=False)
end=D.groupby('scenario',sort=False).tail(1).copy();end['target_pct']=target;end['baseline_combined_pct']=end.baseline_public_pct+private
for label,ref in [('eu',12.57),('longrun',12.)]:
 factor=end.reform_public_pct/(ref-private)
 end[f'gdp_uplift_to_{label}_pct']=(factor-1)*100
 end[f'extra_annual_growth_to_{label}_pct']=(factor**(1/(end.year-2026))-1)*100
 end[f'pension_share_to_{label}_pct']=100*(end.baseline_combined_pct-end.combined_proxy_pct)/(end.baseline_combined_pct-ref)
 end[f'growth_share_to_{label}_pct']=100-end[f'pension_share_to_{label}_pct']
end.to_csv(P/'endpoint_results.csv',index=False)
sens=[]
for name,(N,r,cap,excess_cap) in rates.items():
 rec,cuts=policies[name]
 for turn in [0,.04,.06]:
  for inf in [.01,.02,.03]:sens.append([name,turn,inf,endpoint(N,real_rates(rec,cuts,inf),cap,turn,inf,excess_cap)])
pd.DataFrame(sens,columns=['scenario','renewal_rate','inflation_rate','combined_proxy_pct']).to_csv(P/'sensitivity.csv',index=False)
assert np.allclose(end.combined_proxy_pct,target,atol=1e-7)
for name,z in D.groupby('scenario'):
 assert (z.combined_proxy_pct.iloc[:-1]>target).all(), name
assert np.allclose(I[I.initial_monthly==1000].real_loss_pct,0)
assert (I.real_loss_pct>=-1e-8).all()
assert np.allclose(end.gross_saving_bn,(end.baseline_public_pct-end.reform_public_pct)*end.gdp_bn/100)
# Regression checks: ordered lifetime real losses on displayed incomes and dense grid (plus grouped inputs).
test=np.unique(np.r_[np.arange(0,20001,10),p,500,1000,1800,2000,2500,4000,6000,10000])
losses=[]
for name,(N,r,cap,excess_cap) in rates.items():
 x=test.copy()
 for j in range(N):x=update(x,r[j],test,cap,excess_cap)
 assert np.allclose(x[test<=2*M],test[test<=2*M]);assert np.all(np.diff(x)>=-1e-8)
 loss=1-x[test>0]/test[test>0];assert np.all(np.diff(loss)>=-1e-8),name
 losses.append(loss)
assert np.all(np.diff(np.array(losses),axis=0)>=-1e-8)
ordered=I.pivot(index='initial_monthly',columns='scenario',values='real_loss_pct')[list(settings)]
assert (np.diff(ordered.loc[ordered.index>2*M].to_numpy(),axis=1)>0).all()
print(F.to_string(index=False));print(end.to_string(index=False));print(I.to_string(index=False))
