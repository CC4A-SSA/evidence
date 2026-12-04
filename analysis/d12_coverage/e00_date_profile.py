"""All-ERA step 0: profile ERA 2026.1 season dates in the SSA screen (decision 0011, Context).

Read-only on ERA. Uses A1's config_era_all (cherry-picked separately); prints the counts quoted in 0011.
"""
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow as pa
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import config_era_all as E
cols=['Code','Country','ISO.3166.1.alpha.3','Out.SubInd','Plant.Start','Plant.End','Harvest.Start','Harvest.End','M.Year','M.Year.Start','M.Year.End','Season.Start','Season.End','Product','Latitude','Longitude','plist','Site.ID','MeanT','MeanC','Irrigation.C','Irrigation.T']
t=pq.read_table(E.ERA_AG,columns=cols)
d=pd.DataFrame({n:([None if x is None else x.decode('utf-8','replace') for x in t[n].cast(pa.binary()).to_pylist()] if pa.types.is_string(t[n].type) else t[n].to_pandas()) for n in cols})
d=d[d['ISO.3166.1.alpha.3'].isin(E.SSA)&d['Out.SubInd'].eq('Crop Yield')]
allc=set().union(*[v for k,v in E.PRACTICE_CODES.items()])
d=d[d.plist.fillna('').map(lambda s: bool(set(s.split('-'))&allc))]
d['commodity']=d.Product.map(E.CROP)
thr=set(pd.read_csv(str(__import__('pathlib').Path(__file__).parents[2] / 'data' / 'crop_thresholds_inputs.csv')).commodity)
d=d[d.commodity.isin(thr)&d.Latitude.notna()]
for c in ['Plant.Start','Plant.End','Harvest.Start','Harvest.End']: d[c]=pd.to_datetime(d[c])
print('rows SSA practice crop coords:',len(d),'studies',d.Code.nunique())
P=d['Plant.Start'].notna()
print('\n== planting present: %d rows (%.1f%%), studies with any: %d/%d'%(P.sum(),100*P.mean(),d[P].Code.nunique(),d.Code.nunique()))
pe_na=P&d['Plant.End'].isna(); print('Plant.End missing when Start present:',pe_na.sum())
w=(d['Plant.End']-d['Plant.Start']).dt.days
def bucket(w):
    return pd.cut(w,[-1e9,-1,0,7,14,30,60,90,1e9],labels=['neg','0','1-7','8-14','15-30','31-60','61-90','>90'])
print('planting range width (days), rows:'); print(bucket(w[P]).value_counts(sort=False).to_string())
print('same, studies (max width per study):'); print(bucket(w[P].groupby(d.Code[P]).max()).value_counts(sort=False).to_string())
ps,pe=d['Plant.Start'],d['Plant.End']
month_only=P&(ps.dt.day==1)&(pe==pe+pd.offsets.MonthEnd(0))&(ps.dt.month==pe.dt.month)&(ps.dt.year==pe.dt.year)
multi_month=P&(ps.dt.day==1)&(pe==pe+pd.offsets.MonthEnd(0))&~month_only
first_only=P&(ps.dt.day==1)&(w==0)
print('month-only (1st..last of same month): rows %d studies %d'%(month_only.sum(),d[month_only].Code.nunique()))
print('multi-month (1st..last of later month): rows %d studies %d'%(multi_month.sum(),d[multi_month].Code.nunique()))
print('single date on the 1st (possible month-only coded as day 1): rows %d studies %d'%(first_only.sum(),d[first_only].Code.nunique()))
print('day-of-month of Plant.Start for exact dates (w==0), share on 1st/15th:', ((ps.dt.day==1)&(w==0)).sum()/max(1,(w==0).sum()), ((ps.dt.day==15)&(w==0)).sum()/max(1,(w==0).sum()))
H=d['Harvest.Start'].notna()
print('\n== harvest present: %d rows (%.1f%%); among planted rows %.1f%%'%(H.sum(),100*H.mean(),100*(H&P).sum()/P.sum()))
hw=(d['Harvest.End']-d['Harvest.Start']).dt.days
print('harvest range width:'); print(bucket(hw[H]).value_counts(sort=False).to_string())
print('Harvest.End==Harvest.Start: %.2f of harvest rows'%((hw[H]==0).mean()))
hs,he=d['Harvest.Start'],d['Harvest.End']
hm=H&(hs.dt.day==1)&(he==he+pd.offsets.MonthEnd(0))&(hs.dt.month==he.dt.month)
print('harvest month-only rows',hm.sum())
pm=ps+(pe.fillna(ps)-ps)/2; hmid=hs+(he.fillna(hs)-hs)/2
cyc=(hmid-pm).dt.days
print('\n== cross-year: planting year < harvest year: %d of %d with both'%(((pm.dt.year<hmid.dt.year)&H&P).sum(),(H&P).sum()))
print('planting range spans new year:',(P&(ps.dt.year<pe.dt.year)).sum())
mys=pd.to_numeric(d['M.Year.Start'],errors='coerce'); dy=ps.dt.year-mys
print('Plant.Start year - M.Year.Start:'); print(dy[P].value_counts().sort_index().to_string())
if H.any():
    dyh=hs.dt.year-mys; print('Harvest.Start year - M.Year.Start:'); print(dyh[H].value_counts().sort_index().to_string())
mye=pd.to_numeric(d['M.Year.End'],errors='coerce')
print('aggregated over years (M.Year.End>M.Year.Start):',(mye>mys).sum(),'rows', d[mye>mys].Code.nunique(),'studies')
print('M.Year with decimal season:',d['M.Year'].astype(str).str.contains(r'\.').sum(), '| Season.Start set:',d['Season.Start'].notna().sum())
print('\n== cycle length (harvest mid - planting mid) by crop, rows with both:')
cc=pd.DataFrame({'crop':d.commodity,'cyc':cyc})[H&P]
print(cc.groupby('crop').cyc.describe(percentiles=[.05,.5,.95]).round(0).to_string())
print('cycle <40:',(cc.cyc<40).sum(),' >400:',(cc.cyc>400).sum(), ' negative:',(cc.cyc<0).sum())
# planting date identical across all seasons of a study-site (copied dates?)
g=d[P].groupby(['Code','Site.ID']).agg(ny=('M.Year','nunique'),nd=('Plant.Start','nunique'))
print('\nstudy-sites with >1 season but 1 planting date for all:',((g.ny>1)&(g.nd==1)).sum(),'of',(g.ny>1).sum())
pass  # profile only; no outputs written
