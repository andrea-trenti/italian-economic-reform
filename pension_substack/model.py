import numpy as np, pandas as pd
from pathlib import Path
P=Path(__file__).parent
M=611.85
n=np.array([1688187,2894224,2842180,2740844,2128910,1616775,1048541,492679,252237,151236,450067])
a=np.array([6197,26034,43028,57772,57195,52799,40449,22007,12796,8595,37259])*1e6
# annual amounts / 13 = 13-payment equivalent; rescale by minimum ratio 2024->2026
p=a/n/13*M/598.61
w=n/n.sum()
pi=.02; private=.5; retention=.6; renewal=.04
targets={"Moderate":15.5,"Balanced":15.,"Intensive":14.}
# Constant shares of annual inflation, applied to marginal blocks fixed at entry in real euros.
settings={'Moderate':(20,[1,.3,-.4,-.8,-1.2]),'Balanced':(20,[1,-.1,-.9,-1.2,-1.7]),'Intensive':(20,[1,-1.3,-1.9,-2.3,-2.6])}
blocks=['0–2×','2–3×','3–4×','4–5×','>5×']
def parts(x):
 x=np.asarray(x);return np.stack([np.minimum(x,2*M),np.clip(x-2*M,0,M),np.clip(x-3*M,0,M),np.clip(x-4*M,0,M),np.maximum(x-5*M,0)],axis=-1)
def real_rates(q,inflation=pi):return (1+inflation*np.asarray(q))/(1+inflation)-1
def cohort(x,r,t):return parts(x)@((1+np.asarray(r))**t)
base_r=real_rates([1,1,1,.9,.75]);years=np.arange(2026,2047)
base=np.interp(years,[2026,2027,2028,2029,2041,2044,2050],[15.2,15.4,15.5,15.5,17.1,17.1,16.2])
gdp=np.array([2315*(1.027)**(y-2026) for y in years]); d0=np.interp(years,[2026,2027,2028,2029],[2.9,2.8,2.5,2.1]);d0[years>2029]=2.1+base[years>2029]-15.5

def run(r,cap=1,turn=renewal,inflation=pi,excess_cap=1):
 br=real_rates([1,1,1,.9,.75],inflation); out=[]
 for j in range(len(years)):
  ages=np.arange(j+1); W=np.r_[turn*(1-turn)**ages[:-1],(1-turn)**j]
  out.append(sum(v*(cohort(p,r,t)@w) for t,v in zip(ages,W))/sum(v*(cohort(p,br,t)@w) for t,v in zip(ages,W)))
 return np.array(out)
def endpoint(N,r,cap=1,turn=renewal,inflation=pi,excess_cap=1):return base[N]*run(r,cap,turn,inflation,excess_cap)[N]+private
rates={}; policies={}; feasibility=[]; schedule=[]
for name,(N,q) in settings.items():
 q=np.asarray(q);r=real_rates(q);rates[name]=(N,r,1,1);policies[name]=q
 severe={'Moderate':[1,-.5,-1,-1.5,-2],'Balanced':[1,-1.3,-2,-2.5,-3],'Intensive':[1,-2,-2.8,-3.4,-4]}[name]
 feasibility.append([name,N,endpoint(N,real_rates([1,0,0,0,0])),endpoint(N,r),endpoint(N,real_rates(severe))])
 for j in range(N):
  for b,qr,rr in zip(blocks,q,r):schedule.append([name,N,2027+j,b,qr*100,pi*qr*100,rr*100])
pd.DataFrame(schedule,columns=['scenario','years','year','marginal_block','inflation_recognised_pct','net_nominal_change_pct','net_real_change_pct']).to_csv(P/'policy_schedule.csv',index=False)
F=pd.DataFrame(feasibility,columns=['scenario','years','freeze_above_2x_pct','fixed_policy_pct','severe_alternative_pct']);F.to_csv(P/'feasibility.csv',index=False)
rows=[]; indiv=[]; history=[]
for name,(N,r,cap,excess_cap) in rates.items():
 ratio=run(r,cap,excess_cap=excess_cap); pub=base*ratio; sav=base-pub
 for j in range(N+1):
  rows.append([name,years[j],gdp[j],base[j],pub[j],pub[j]+private,sav[j]*gdp[j]/100,retention*sav[j]*gdp[j]/100,d0[j],d0[j]-retention*sav[j],sav[j]*gdp[j]/100/(1+pi)**j,retention*sav[j]*gdp[j]/100/(1+pi)**j])
 for initial in [500,1000,1800,2000,2500,4000,6000,10000]:
  x=initial; b=initial
  history.append([name,initial,2026,x,x,b,b])
  for j in range(1,N+1):
   x=cohort(initial,r,j); b=cohort(initial,base_r,j); history.append([name,initial,2026+j,x,x*(1+pi)**j,b,b*(1+pi)**j])
  indiv.append([name,initial,x,(1-x/initial)*100,x*(1+pi)**N,(x*(1+pi)**N/initial-1)*100,b,b*(1+pi)**N,100*(1-x/b)])
D=pd.DataFrame(rows,columns=['scenario','year','gdp_bn','baseline_public_pct','reform_public_pct','combined_proxy_pct','gross_saving_bn','net_saving_bn','baseline_deficit_pct','reform_deficit_pct','gross_saving_2026_eur_bn','net_saving_2026_eur_bn']); D.to_csv(P/'annual_results.csv',index=False)
I=pd.DataFrame(indiv,columns=['scenario','initial_monthly','final_real_monthly','real_loss_pct','final_nominal_monthly','nominal_change_pct','ordinary_final_real_monthly','ordinary_final_nominal_monthly','loss_vs_ordinary_pct']);I.to_csv(P/'individual_results.csv',index=False)
pd.DataFrame(history,columns=['scenario','initial_monthly','year','real_monthly','nominal_monthly','ordinary_real_monthly','ordinary_nominal_monthly']).to_csv(P/'individual_annual.csv',index=False)
S=pd.DataFrame({'beneficiaries':n,'annual_amount_eur':a,'monthly_2026_equivalent':p}); S.to_csv(P/'inps_2024_grouped.csv',index=False)
end=D.groupby('scenario',sort=False).tail(1).copy();end['target_pct']=end.scenario.map(targets);end['gap_to_target_pp']=end.combined_proxy_pct-end.target_pct;end['gap_to_14_pp']=end.combined_proxy_pct-14.;end['gdp_uplift_to_14_pct']=100*(end.reform_public_pct/(14-private)-1);end['extra_annual_growth_to_14_pct']=100*((end.reform_public_pct/(14-private))**(1/(end.year-2026))-1);end['baseline_combined_pct']=end.baseline_public_pct+private
for label,ref in [('eu',12.57),('longrun',12.)]:
 factor=end.reform_public_pct/(ref-private)
 end[f'gdp_uplift_to_{label}_pct']=(factor-1)*100
 end[f'extra_annual_growth_to_{label}_pct']=(factor**(1/(end.year-2026))-1)*100
 end[f'pension_share_to_{label}_pct']=100*(end.baseline_combined_pct-end.combined_proxy_pct)/(end.baseline_combined_pct-ref)
 end[f'growth_share_to_{label}_pct']=100-end[f'pension_share_to_{label}_pct']
end.to_csv(P/'endpoint_results.csv',index=False)
sens=[]
for name,(N,r,cap,excess_cap) in rates.items():
 rec=policies[name]
 for turn in [0,.04,.06]:
  for inf in [.01,.02,.03]:sens.append([name,turn,inf,endpoint(N,real_rates(rec,inf),cap,turn,inf,excess_cap)])
pd.DataFrame(sens,columns=['scenario','renewal_rate','inflation_rate','combined_proxy_pct']).to_csv(P/'sensitivity.csv',index=False)
assert np.allclose(I[I.initial_monthly==1000].real_loss_pct,0)
assert np.allclose(parts(p).sum(axis=1),p)
assert np.allclose(end.gross_saving_bn,(end.baseline_public_pct-end.reform_public_pct)*end.gdp_bn/100)
assert (I.real_loss_pct>=-1e-8).all()
for name,(N,q) in settings.items():
 assert np.all(np.diff(q)<=0)
 x=np.arange(0,20001,10); y=cohort(x,real_rates(q),N)
 assert np.all(np.diff(y)>=0) and np.allclose(x[x<=2*M],y[x<=2*M])
 assert np.all(np.diff(1-y[1:]/x[1:])>=-1e-8)
assert (end.gap_to_target_pp.abs()<=.005).all()
assert np.allclose(end.year,2046)
assert np.allclose(end.net_saving_bn,retention*end.gross_saving_bn)
assert np.allclose(end.reform_deficit_pct,end.baseline_deficit_pct-retention*(end.baseline_public_pct-end.reform_public_pct))
for initial, group in I.groupby('initial_monthly',sort=False):
 assert np.all(np.diff(group.final_real_monthly)<=1e-8)
assert np.allclose(I[I.initial_monthly==6000].final_real_monthly,[3554.11,3149.76,2497.28],atol=.03)
detail=[]
for name,(N,q) in settings.items():
 for initial in [500,1000,1800,2000,2500,4000,6000,10000]:
  for b,amount,share in zip(blocks,parts(initial),q):
   nominal=amount*(1+pi*share)**N
   detail.append([name,initial,b,amount,100*share,100*pi*share,nominal/(1+pi)**N,nominal])
B=pd.DataFrame(detail,columns=['scenario','initial_monthly','marginal_block','initial_block_eur','inflation_share_pct','annual_nominal_change_pct','final_real_block_eur','final_nominal_block_eur'])
B.to_csv(P/'individual_blocks.csv',index=False)
check=B.groupby(['scenario','initial_monthly'])[['final_real_block_eur','final_nominal_block_eur']].sum().reset_index().merge(I,on=['scenario','initial_monthly'])
assert np.allclose(check.final_real_block_eur,check.final_real_monthly)
assert np.allclose(check.final_nominal_block_eur,check.final_nominal_monthly)
print(end.to_string(index=False))
