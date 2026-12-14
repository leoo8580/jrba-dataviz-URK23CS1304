# AI-assisted (ChatGPT), checked by me.
import os,sys
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from charts import load_sales,load_bills
from viz_utils import CATEGORY_COLOURS,PALETTE,format_inr

def outlet_options(sales): return ['All outlets']+sorted(sales.outlet.unique().tolist())
def panel_data(sales,bills,outlet='All outlets'):
    s=sales if outlet=='All outlets' else sales[sales.outlet.eq(outlet)]
    b=bills if outlet=='All outlets' else bills[bills.outlet.eq(outlet)]
    monthly=s.assign(month=s.date.dt.strftime('%Y-%m')).groupby('month').revenue.sum().astype(int)
    cats=s.groupby('category').revenue.sum().reindex(sorted(s.category.unique())).astype(int).sort_values()
    b=b.assign(day=b.date.dt.dayofweek); heat=b.pivot_table(index='day',columns='hour',values='bill_id',aggfunc='count',fill_value=0)
    heat=heat.reindex(index=range(7),columns=range(6,23),fill_value=0); heat.index=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
    return monthly,cats,heat

def build_dashboard(sales,bills):
    fig=make_subplots(rows=2,cols=2,specs=[[{'colspan':2},None],[{},{}]],subplot_titles=('Monthly revenue','Revenue by category','Customer visits by day and hour'))
    opts=outlet_options(sales)
    for opt in opts:
        m,c,h=panel_data(sales,bills,opt); visible=(opt=='All outlets')
        fig.add_trace(go.Scatter(x=m.index,y=m.values,mode='lines+markers',name=opt,visible=visible,customdata=[format_inr(v) for v in m.values],hovertemplate='%{x}<br>Revenue: %{customdata}<extra></extra>'),row=1,col=1)
        fig.add_trace(go.Bar(x=c.values,y=c.index,orientation='h',name=opt,visible=visible,marker_color=[CATEGORY_COLOURS.get(k,PALETTE['blue']) for k in c.index],customdata=[format_inr(v) for v in c.values],hovertemplate='%{y}<br>Revenue: %{customdata}<extra></extra>'),row=2,col=1)
        fig.add_trace(go.Heatmap(z=h.values,x=list(h.columns),y=list(h.index),name=opt,visible=visible,colorscale=[[0,'#FFFFFF'],[1,PALETTE['blue']]],hovertemplate='Day: %{y}<br>Hour: %{x}:00<br>Bills: %{z}<extra></extra>'),row=2,col=2)
    buttons=[]
    for i,opt in enumerate(opts):
        mask=[j//3==i for j in range(len(opts)*3)]
        buttons.append(dict(label=opt,method='update',args=[{'visible':mask},{'title.text':f'Thenkoodu Kaapi — {opt}'}]))
    fig.update_layout(title='Thenkoodu Kaapi — All outlets',updatemenus=[dict(buttons=buttons,active=0,x=1,y=1.18)],height=780)
    fig.update_yaxes(rangemode='tozero',row=1,col=1,title='Revenue (₹)'); fig.update_xaxes(title='Month',row=1,col=1)
    fig.update_xaxes(title='Revenue (₹)',row=2,col=1,rangemode='tozero'); fig.update_yaxes(title='Category',row=2,col=1)
    fig.update_xaxes(title='Hour of day',row=2,col=2); fig.update_yaxes(title='Day of week',row=2,col=2)
    return fig
def write_dashboard(fig,path='docs/index.html'):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True); fig.write_html(path,include_plotlyjs='cdn',full_html=True); return path
def main(argv=None):
    fig=build_dashboard(load_sales(),load_bills()); path=write_dashboard(fig); print(f'Dashboard: {len(fig.data)} traces, {len(outlet_options(load_sales()))} outlet options'); print(f'Saved {path} ({os.path.getsize(path)/1024:.0f} KB)'); return 0
if __name__=='__main__': sys.exit(main())
