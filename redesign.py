# AI-assisted (ChatGPT), checked by me.
import os,sys,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from charts import load_sales,SOURCE,_finish
from viz_utils import PALETTE,GREY,CATEGORY_COLOURS
DEUTAN=[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]]
def weekday_weekend(sales):
    d=sales.groupby(['outlet','date']).revenue.sum().reset_index(); d['kind']=d.date.dt.dayofweek.map(lambda x:'Weekend' if x>=5 else 'Weekday')
    a=d.groupby('kind').revenue.mean(); return {'Weekday':int(round(a['Weekday'])),'Weekend':int(round(a['Weekend']))}
def lie_factor(v1,v2,axis_min=0):
    data=(v2-v1)/v1; shown=((v2-axis_min)-(v1-axis_min))/(v1-axis_min)
    return round(shown/data,2)
def monthly_items(sales):
    d=sales[sales.category.isin(['Filter Coffee','Cold Coffee'])].assign(month=sales.date.dt.strftime('%Y-%m'))
    return d.pivot_table(index='month',columns='category',values='items',aggfunc='sum').reindex(columns=['Filter Coffee','Cold Coffee']).astype(int)
def city_share(sales):
    s=sales.groupby('city').revenue.sum(); return (s/s.sum()*100).round(1).sort_values(ascending=False)
def _rgb(c):
    h=c.lstrip('#'); return [int(h[i:i+2],16)/255 for i in (0,2,4)]
def relative_luminance(colour):
    vals=[]
    for c in _rgb(colour): vals.append(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return round(.2126*vals[0]+.7152*vals[1]+.0722*vals[2],4)
def contrast_ratio(c1,c2):
    a,b=relative_luminance(c1),relative_luminance(c2); return round((max(a,b)+.05)/(min(a,b)+.05),2)
def simulate_deuteranopia(colour):
    x=[]
    for c in _rgb(colour): x.append(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    y=[max(0,min(1,sum(row[i]*x[i] for i in range(3)))) for row in DEUTAN]
    rgb=[]
    for v in y:
        z=12.92*v if v<=.0031308 else 1.055*(v**(1/2.4))-.055
        rgb.append(round(z*255))
    return '#'+''.join(f'{v:02X}' for v in rgb)
def colour_distance(c1,c2): return round(math.dist([int(c1.lstrip('#')[i:i+2],16) for i in (0,2,4)],[int(c2.lstrip('#')[i:i+2],16) for i in (0,2,4)]),1)
def fix_chart1(ww):
    fig,ax=plt.subplots(figsize=(8,5)); names=['Weekday','Weekend']; vals=[ww[x] for x in names]; diff=(vals[1]/vals[0]-1)*100
    ax.bar(names,vals,color=[PALETTE['blue'],PALETTE['orange']]); ax.set(title=f'Weekend revenue is {diff:.1f}% higher per outlet-day',xlabel='Day type',ylabel='Average revenue per outlet-day (₹)'); ax.set_ylim(0,max(vals)*1.2)
    for i,v in enumerate(vals): ax.text(i,v,f'₹{v:,.0f}',ha='center',va='bottom')
    return _finish(fig)
def fix_chart2(items):
    fig,ax=plt.subplots(figsize=(8,5)); ax.plot(items.index,items['Filter Coffee'],marker='o',color=PALETTE['blue']); ax.plot(items.index,items['Cold Coffee'],marker='o',color=PALETTE['orange'])
    ax.set(title='Filter coffee remains ahead of cold coffee in every month',xlabel='Month',ylabel='Cups sold (cups)'); ax.set_ylim(0,items.values.max()*1.15); ax.tick_params(axis='x',rotation=45)
    for name,col in [('Filter Coffee',PALETTE['blue']),('Cold Coffee',PALETTE['orange'])]: ax.text(len(items)-.7,items[name].iloc[-1],name,color=col,fontsize=8)
    return _finish(fig)
def fix_chart3(share):
    fig,ax=plt.subplots(figsize=(8,5)); s=share.sort_values(); ax.barh(s.index,s.values,color=PALETTE['blue']); ax.set(title='Chennai contributes the largest share of revenue',xlabel='Share of total revenue (%)',ylabel='City'); ax.set_xlim(0,max(s.values)*1.2)
    for i,v in enumerate(s.values): ax.text(v,i,f'{v:.1f}%',va='center')
    return _finish(fig)
def main(argv=None):
    s=load_sales(); ww=weekday_weekend(s); items=monthly_items(s); share=city_share(s); os.makedirs('out',exist_ok=True)
    figs=[fix_chart1(ww),fix_chart2(items),fix_chart3(share)]
    for i,f in enumerate(figs,1): f.savefig(f'out/fixed{i}.png',dpi=150); plt.close(f)
    print(f"Weekday Rs {ww['Weekday']}, weekend Rs {ww['Weekend']}: lie factor {lie_factor(40446,48236,38000):.2f} (axis from 38000), {lie_factor(40446,48236,0):.1f} (axis from 0)")
    may=items.loc['2025-05']; print(f"May 2025: Filter Coffee {may['Filter Coffee']} cups, Cold Coffee {may['Cold Coffee']} cups (ratio {may['Filter Coffee']/may['Cold Coffee']:.2f})")
    print('City share: '+', '.join(f'{k} {v:.1f}%' for k,v in share.items()))
    print(f"Contrast on white: yellow #F0E442 {contrast_ratio('#F0E442','#FFFFFF'):.2f}, navy #1F3864 {contrast_ratio('#1F3864','#FFFFFF'):.2f}")
    red,green=simulate_deuteranopia('#D62728'),simulate_deuteranopia('#2CA02C'); blue,orange=simulate_deuteranopia('#0072B2'),simulate_deuteranopia('#E69F00')
    print(f'Deuteranopia: red -> {red}, green -> {green}, distance {colour_distance('#D62728','#2CA02C'):.1f} -> {colour_distance(red,green):.1f}')
    print(f'Deuteranopia: blue -> {blue}, orange -> {orange}, distance {colour_distance('#0072B2','#E69F00'):.1f} -> {colour_distance(blue,orange):.1f}')
    return 0
if __name__=='__main__': sys.exit(main())
