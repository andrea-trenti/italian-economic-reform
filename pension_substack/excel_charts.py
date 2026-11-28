from model import *
from artifact_tool import Workbook, SpreadsheetFile
from PIL import Image
from io import BytesIO
wb=Workbook.create();charts={};palette=['#4472C4','#A5A5A5','#5B9BD5','#264478','#7F9B86','#B7C9E2']
def add(idx,title,caption,headers,rows,typ='bar',stack=False,fmt='0.0',extra=None):
 s=wb.worksheets.add(f'{idx:02d}'); rows=[[str(r[0]),*[None if v is None else float(v) for v in r[1:]]] for r in rows]
 s.get_range_by_indexes(0,0,len(rows)+1,len(headers)).values=[headers]+rows
 s.get_range_by_indexes(0,0,1,len(headers)).format={'fill':'#E7E6E6','font':{'bold':True,'color':'#333333'}}
 s.get_range('A:A').format.column_width=26
 s.get_range_by_indexes(1,1,len(rows),len(headers)-1).set_number_format(fmt)
 s.get_range('A70').values=[[caption]]
 urls=pd.read_csv(P/'sources.csv').url.tolist(); source_idx={1:0,2:1,3:15,4:16,5:6,7:0,8:11,9:10,12:0,13:17};
 if idx in source_idx:s.get_range('A71').values=[[urls[source_idx[idx]]]]
 def make(data,head,ctitle,top,bottom):
  c=s.charts.add('line' if typ=='line' else 'bar',data)
  if typ!='line':
   c.bar_options.direction='bar' if typ=='bar' else 'column';c.bar_options.grouping='stacked' if stack else 'clustered'
  c.title_text=ctitle;c.has_legend=len(head)>2;c.legend.position='bottom';c.set_position(f'H{top}',f'U{bottom}')
  c.title_text_style.font_size=16;c.title_text_style.bold=False
  c.x_axis.text_style.font_size=12;c.y_axis.text_style.font_size=12
  c.y_axis.number_format_code=fmt
  c.legend.text_style.font_size=11
  for j,ser in enumerate(c.series.items):
   color=palette[j%len(palette)]
   if idx in (10,12):color=['#999999','#5B9BD5','#4472C4','#264478','#7F9B86','#B4B4B4'][j]
   if typ=='line':ser.line.color=color;ser.line.width=2.3
   else:ser.format.fill.set_solid_color(color)
  if typ=='bar':c.x_axis.orientation='maxMin'
  if typ!='line' and idx!=11:
   c.data_labels.show_value=True;c.data_labels.position='center' if stack else 'outEnd';c.data_labels.number_format_code=fmt;c.data_labels.text_style.font_size=11
  if idx in (7,10):c.y_axis.min=12;c.y_axis.max=18;c.y_axis.major_unit=1
  if typ=='line':
   c.display_blanks_as='gap';c.x_axis.tick_label_interval=4 if len(rows)>10 else 1
  return c
 make(s.get_range_by_indexes(0,0,len(rows)+1,len(headers)),headers,title,2,23 if extra is None else 22)
 last=23
 if extra:
  eh,er,et=extra;er=[[str(r[0]),*map(float,r[1:])] for r in er];s.get_range_by_indexes(29,0,len(er)+1,len(eh)).values=[eh]+er
  make(s.get_range_by_indexes(29,0,len(er)+1,len(eh)),eh,et,23,43);last=43
 im=Image.open(BytesIO(wb.render({'sheet_name':s.name,'range':f'H2:U{last}','scale':2}).data)); im=im.crop((80,40,im.width,im.height)).convert('RGB');im.save(P/'charts'/f'{idx:02d}.png')
 charts[idx]=(f'{idx:02d}.png',caption);print('Rendered',idx,im.size,flush=True)
def simple(i,t,c,lab,v,fmt='0.0'):add(i,t,c,['Category','Value'],list(zip(lab,v)),fmt=fmt)
simple(1,'Italian public expenditure, 2026 (€bn)','Source: Italian Parliament, April 2026 DFP; other expenditure is residual.',['Pensions','Other expenditure'],[352.44,1184.655-352.44],'0')
simple(2,'Pension expenditure, 2024 (% of GDP)','Source: Eurostat ESSPROS (spr_exp_pens), 2024 extraction via Silver Data Lab.',['Italy','Austria','France','EU-27'],[15.85,15.38,14.98,12.57],'0.00')
tot=np.array([16.6,13.7,11.5,10.2,10,9.5]);pr=np.array([.5,.3,.7,3.7,2,2]);add(3,'Public and private pension benefits (% of GDP)','Source: OECD Pensions at a Glance 2025, Table 8.3; 2021, France 2022. Components rounded.',['Country','Public (derived)','Private'],list(zip(['Italy','France','Germany','Netherlands','Sweden','Denmark'],tot-pr,pr)),stack=True)
simple(4,'Future net pension replacement rate (%)','Source: OECD Pensions at a Glance 2025, Table 4.4; full-career average earner.',['Netherlands','Spain','Italy','Denmark','France','Germany'],[96,86.3,79,77.1,70,53.3])
simple(5,'Employment rate, ages 20–64, 2025 (%)','Source: Eurostat, employment annual statistics, 2025.',['Netherlands','Sweden','EU-27','Italy'],[83.4,81.8,76.1,67.6])
simple(6,'Illustrative annual gross pension (€)','Source: author calculation; 40-year career, 2% accrual, 33% contribution, 5.608% conversion. DB = earnings-related.',['100% DB','80% DB','30% DB','0% DB'],[32000,30041.536,25145.376,22207.68],'#,##0')
xx=[2020,2024,2026,2029,2041,2044,2050,2070];yy=[16.9,15.3,15.2,15.5,17.1,17.1,16.2,14];yr=np.arange(2020,2071);add(7,'Public pension expenditure (% of GDP)','Source: April 2026 DFP, Italian Parliament; annual values interpolated between source anchors.',['Year','Public pension expenditure'],list(zip(yr,np.interp(yr,xx,yy))),typ='line')
add(8,'Marginal portions of a €6,118.50 pension','Source: INPS 2026 minimum €611.85; author illustration. First two minima fully protected.',['Pension','0–2×','2–3×','3–4×','4–5×','Above 5×'],[['Monthly amount',2*M,M,M,M,5*M]],stack=True,fmt='€#,##0')
weights=parts(p).T@w/(p@w)*100
simple(9,'Share of pension income by marginal block (%)','Source: INPS 2024 Table 7; grouped-mean reconstruction in 2026 euros.',['First 2×','2–3×','3–4×','4–5×','Above 5×'],weights)
def trajectories(col,basevals,refs):return [[y,basevals[j],*[D.loc[(D.scenario==n)&(D.year==y),col].iloc[0] if ((D.scenario==n)&(D.year==y)).any() else None for n in settings],*refs] for j,y in enumerate(years)]
add(10,'Combined pension expenditure (% of GDP)','Source: author model; public baseline plus 0.5% of GDP private proxy. All three scenarios run from 2027 to 2046 with fixed annual rates.',['Year','Baseline',*settings,'14% objective','EU reference'],trajectories('combined_proxy_pct',base+private,[14,12.57]),typ='line')
initials=[500,1000,1800,2000,2500,4000,6000];heads=['Initial pension','Initial',*settings]
def pensionrows(col):return [[f'€{v:,}',v,*[I.loc[(I.scenario==n)&(I.initial_monthly==v),col].iloc[0] for n in settings]] for v in initials]
add(11,'Final monthly pension: real (2026 euros)','Source: author model; all scenarios run for 20 years, 2027–2046. Gross amounts.',heads,pensionrows('final_real_monthly'),typ='column',fmt='€#,##0',extra=(heads,pensionrows('final_nominal_monthly'),'Final monthly pension: nominal euros'))
add(12,'General-government deficit (% of GDP)','Source: April 2026 DFP to 2029; author conditional baseline thereafter. All net savings retained.',['Year','Baseline',*settings,'3% reference'],trajectories('reform_deficit_pct',d0,[3]),typ='line')
simple(13,'Assets earmarked for retirement, 2024 (% of GDP)','Source: OECD Pensions at a Glance 2025, pension assets indicator.',['Denmark','Switzerland','Netherlands','Sweden'],[206.4,166.9,150.9,115.8])
add(14,'Additional annual GDP growth, 2027–2046 (%)','Source: author calculation; 20-year horizon, public pension outlays held constant at the 2046 endpoint and private proxy fixed.',['Scenario','14% objective','EU 12.57%','12% objective'],[[n,*end.loc[end.scenario==n,['extra_annual_growth_to_14_pct','extra_annual_growth_to_eu_pct','extra_annual_growth_to_longrun_pct']].iloc[0]] for n in settings],typ='column',fmt='0.00')
s=wb.worksheets.add('Policy');headers=['Marginal portion','Moderate (15.5%)','Balanced (15.0%)','Intensive (14.0%)'];s.get_range('A1:D1').values=[headers]
for i,b in enumerate(blocks):s.get_range_by_indexes(i+1,0,1,4).values=[[b,*[f'{q[i]*100:.0f}%  |  {q[i]*2:+.1f}%'  for N,q in settings.values()]]]
s.get_range('A1:D6').format.column_width=25;s.get_range('A1:D6').format.row_height=30;s.get_range('A1:D1').format={'fill':'#E7E6E6','font':{'bold':True},'row_height':30};s.get_range('A2:A6').format.font.bold=True
im=Image.open(BytesIO(wb.render({'sheet_name':'Policy','range':'A1:D6','scale':2}).data));im.crop((80,40,im.width,im.height)).save(P/'charts'/'policy.png')
SpreadsheetFile.export_xlsx(wb).save(str(P/'Pension_Charts.xlsx'))
