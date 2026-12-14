# AI-assisted (ChatGPT), checked by me.
import os, sys, calendar
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from viz_utils import CATEGORIES, CATEGORY_COLOURS, PALETTE, GREY

SOURCE = "Source: Thenkoodu Kaapi sales data, 2025"

def load_sales(path="data/daily_sales.csv"):
    return pd.read_csv(path, parse_dates=["date"])
def load_bills(path="data/bills.csv"):
    return pd.read_csv(path, parse_dates=["date"])
def load_weather(path="data/weather.csv"):
    return pd.read_csv(path, parse_dates=["date"])
def monthly_revenue(sales):
    return sales.assign(month=sales.date.dt.strftime('%Y-%m')).groupby('month').revenue.sum().astype(int)
def outlet_revenue(sales):
    return sales.groupby('outlet').revenue.sum().sort_values(ascending=False).astype(int)
def category_mix(sales):
    p=sales.pivot_table(index='outlet',columns='category',values='revenue',aggfunc='sum',fill_value=0)
    p=p.reindex(index=outlet_revenue(sales).index,columns=CATEGORIES,fill_value=0)
    return p.div(p.sum(axis=1),axis=0).mul(100).round(1)
def bill_stats(bills):
    a=bills.amount
    return {'bills':int(a.count()),'median':int(a.median()),'q1':int(a.quantile(.25)),'q3':int(a.quantile(.75)),
            'mean':round(float(a.mean()),2),'pct_over_1000':round(float((a>1000).mean()*100),1)}
def temp_vs_cold_coffee(sales,weather):
    cold=sales[sales.category.eq('Cold Coffee')][['date','outlet','city','items']].rename(columns={'items':'cold_coffee_items'})
    df=cold.merge(weather,on=['date','city'],how='inner')[['date','outlet','city','max_temp_c','cold_coffee_items']]
    return df,round(float(df.max_temp_c.corr(df.cold_coffee_items)),2)
def _finish(fig):
    fig.tight_layout(rect=(0,.04,1,1)); fig.text(.01,.01,SOURCE,fontsize=8); return fig
def chart_q1(monthly):
    # AI-assisted fix: convert rupees to lakh before plotting because the axis is labelled ₹ lakh.
    fig, ax = plt.subplots(figsize=(8, 5))
    revenue_lakh = monthly.astype(float) / 100000
    ax.plot(monthly.index, revenue_lakh, marker='o', color=PALETTE['blue'])
    best_month = monthly.idxmax()
    ax.set_title(f'Revenue peaked in {best_month} at ₹{monthly.max()/100000:.1f} lakh')
    ax.set_xlabel('Month in 2025')
    ax.set_ylabel('Revenue (₹ lakh)')
    ax.set_ylim(bottom=0)
    ax.tick_params(axis='x', rotation=45)
    return _finish(fig)
def chart_q2(outlets):
    fig,ax=plt.subplots(figsize=(8,5)); s=outlets.sort_values()
    ax.barh(s.index,s.values/100000,color=PALETTE['blue']); ax.set(title=f'{s.index[-1]} leads outlet revenue',xlabel='Revenue (₹ lakh)',ylabel='Outlet'); ax.set_xlim(0,s.max()/100000*1.12)
    return _finish(fig)
def chart_q3(mix):
    fig,ax=plt.subplots(figsize=(8,5)); left=pd.Series(0.0,index=mix.index)
    for c in CATEGORIES:
        ax.barh(mix.index,mix[c],left=left,label=c,color=CATEGORY_COLOURS[c]); left+=mix[c]
    ax.set(title='Every outlet has a distinct category sales mix',xlabel='Share of outlet revenue (%)',ylabel='Outlet',xlim=(0,100)); ax.legend(ncol=3,fontsize=8,loc='lower center',bbox_to_anchor=(.5,-.28))
    return _finish(fig)
def chart_q4(bills):
    fig,ax=plt.subplots(figsize=(8,5)); vals=bills.amount
    ax.hist(vals,bins=30,color=PALETTE['blue'],edgecolor=GREY); med=vals.median(); avg=vals.mean()
    ax.axvline(med,color=PALETTE['orange'],lw=2,label=f'Median ₹{med:.0f}'); ax.axvline(avg,color=PALETTE['vermillion'],lw=2,label=f'Average ₹{avg:.2f}')
    ax.set(title='Most customer bills are modest, with a long high-value tail',xlabel='Bill amount (₹)',ylabel='Number of bills'); ax.set_xlim(left=0); ax.legend()
    return _finish(fig)
def chart_q5(df,r):
    fig,ax=plt.subplots(figsize=(8,5)); ax.scatter(df.max_temp_c,df.cold_coffee_items,s=12,alpha=.45,color=PALETTE['orange'],edgecolors='none')
    ax.set(title=f'Warmer days align with more cold coffee sales (r = {r:.2f})',xlabel='Maximum temperature (°C)',ylabel='Cold coffee cups per outlet-day'); ax.set_ylim(bottom=0)
    return _finish(fig)
def main(argv=None):
    s,b,w=load_sales(),load_bills(),load_weather(); m=monthly_revenue(s); o=outlet_revenue(s); mix=category_mix(s); stats=bill_stats(b); df,r=temp_vs_cold_coffee(s,w)
    os.makedirs('out',exist_ok=True)
    for i,fig in enumerate([chart_q1(m),chart_q2(o),chart_q3(mix),chart_q4(b),chart_q5(df,r)],1): fig.savefig(f'out/q{i}.png',dpi=150); plt.close(fig)
    best=m.idxmax(); low=m.idxmin()
    print(f'Rows: {len(s)} (outlets {s.outlet.nunique()}, days {s.date.nunique()})')
    print(f'Total revenue: Rs {int(s.revenue.sum())}')
    print(f'Best month: {best} (Rs {int(m[best])}), lowest: {low} (Rs {int(m[low])})')
    print(f'Top outlet: {o.index[0]} (Rs {int(o.iloc[0])})')
    print(f"Bills: median Rs {stats['median']}, average Rs {stats['mean']:.2f}, over Rs 1000: {stats['pct_over_1000']:.1f}%")
    print(f'Temperature vs cold coffee: r = {r:.2f}')
    return 0
if __name__=='__main__': sys.exit(main())
