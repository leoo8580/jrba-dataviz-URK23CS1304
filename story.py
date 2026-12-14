# AI-assisted (ChatGPT), checked by me.
import os,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from charts import load_sales,SOURCE,_finish
from viz_utils import CATEGORIES,PALETTE,GREY

def monthly_mix(sales):
    d=sales.assign(month=sales.date.dt.strftime('%Y-%m')); p=d.pivot_table(index='month',columns='category',values='revenue',aggfunc='sum').reindex(columns=CATEGORIES)
    return p.div(p.sum(axis=1),axis=0).mul(100).round(1)
def story_chart(mix):
    fig,ax=plt.subplots(figsize=(10,6))
    for c in CATEGORIES:
        col=PALETTE['orange'] if c=='Cold Coffee' else GREY; lw=3 if c=='Cold Coffee' else 1.4
        ax.plot(mix.index,mix[c],color=col,lw=lw)
        ax.text(len(mix)-.7,mix[c].iloc[-1],c,fontsize=8,color=col)
    peak=mix['Cold Coffee'].idxmax(); low=mix['Cold Coffee'].idxmin()
    ax.annotate(f'Peak: {mix.loc[peak,"Cold Coffee"]:.1f}% ({peak})',xy=(peak,mix.loc[peak,'Cold Coffee']),xytext=(2,22),textcoords='offset points',arrowprops={'arrowstyle':'->'})
    ax.annotate(f'Low: {mix.loc[low,"Cold Coffee"]:.1f}% ({low})',xy=(low,mix.loc[low,'Cold Coffee']),xytext=(-80,25),textcoords='offset points',arrowprops={'arrowstyle':'->'})
    ax.set(title='Cold coffee reached 19.5% of monthly revenue at its May 2025 peak',xlabel='Month in 2025',ylabel='Share of monthly revenue (%)'); ax.tick_params(axis='x',rotation=45)
    return _finish(fig)
def main(argv=None):
    m=monthly_mix(load_sales()); os.makedirs('out',exist_ok=True); f=story_chart(m); f.savefig('out/story.png',dpi=150); plt.close(f)
    s=m['Cold Coffee']; print(f'Cold Coffee share: Jan {s.iloc[0]:.1f}%, peak {s.idxmax()} {s.max():.1f}%, low {s.idxmin()} {s.min():.1f}%'); print('Saved out/story.png'); return 0
if __name__=='__main__': sys.exit(main())
