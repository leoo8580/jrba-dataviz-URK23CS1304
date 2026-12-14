import matplotlib
matplotlib.use("Agg")
import pandas as pd
import pytest
import charts
import dashboard
import redesign
import story
import viz_utils

@pytest.fixture(scope="module")
def sales(): return charts.load_sales()
@pytest.fixture(scope="module")
def bills(): return charts.load_bills()
@pytest.fixture(scope="module")
def weather(): return charts.load_weather()

def test_total_revenue(sales): assert int(sales["revenue"].sum()) == 124582860
def test_format_inr_indian_grouping(): assert viz_utils.format_inr(1234567) == "₹12,34,567"
def test_lie_factor_axis_from_zero_is_one(): assert redesign.lie_factor(100,150,0) == 1.0
def test_dashboard_has_one_option_per_outlet(sales): assert dashboard.outlet_options(sales) == ["All outlets"] + sorted(sales["outlet"].unique())


def test_hex_to_rgb_accepts_hash_and_short_form():
    assert viz_utils.hex_to_rgb("#E69F00") == (230,159,0)
    assert viz_utils.hex_to_rgb("#fff") == (255,255,255)


def test_format_inr_uses_indian_grouping_for_lakh_and_crore():
    assert viz_utils.format_inr(1234567) == "₹12,34,567"
    assert viz_utils.format_inr(124582860) == "₹12,45,82,860"


def test_nice_ceiling_keeps_exact_nice_values():
    assert viz_utils.nice_ceiling(87) == 100
    assert viz_utils.nice_ceiling(250) == 250
    assert viz_utils.nice_ceiling(1234567) == 2000000


def test_pct_share_divides_by_sum():
    assert viz_utils.pct_share([1,1,2]) == [25.0,25.0,50.0]
    with pytest.raises(ValueError): viz_utils.pct_share([0,0])


def test_moving_average_includes_current_observation():
    assert viz_utils.moving_average([1,2,3,4,5],3) == [None,None,2.0,3.0,4.0]


def test_scale_colour_uses_full_range_and_clamps():
    assert viz_utils.scale_colour(50,0,100) == "#80B8D8"
    assert viz_utils.scale_colour(150,100,200) == "#80B8D8"

# Additional module coverage

def test_monthly_revenue_has_twelve_months_and_expected_may(sales):
    m=charts.monthly_revenue(sales); assert len(m)==12 and int(m['2025-05'])==11451250

def test_outlet_revenue_sorted_descending(sales):
    o=charts.outlet_revenue(sales); assert o.index[0]=='T Nagar' and o.is_monotonic_decreasing

def test_category_mix_rows_sum_to_one_hundred(sales):
    mix=charts.category_mix(sales); assert list(mix.columns)==viz_utils.CATEGORIES
    assert mix.sum(axis=1).between(99.8,100.2).all()

def test_bill_stats_quantiles(bills):
    st=charts.bill_stats(bills); assert (st['bills'],st['median'],st['q1'],st['q3'])==(6000,165,115,240)

def test_temperature_join_and_correlation(sales,weather):
    df,r=charts.temp_vs_cold_coffee(sales,weather); assert len(df)==2920 and r==.91

def test_all_chart_functions_return_one_axes(sales,bills,weather):
    m=charts.monthly_revenue(sales); o=charts.outlet_revenue(sales); mix=charts.category_mix(sales)
    df,r=charts.temp_vs_cold_coffee(sales,weather)
    figs=[charts.chart_q1(m),charts.chart_q2(o),charts.chart_q3(mix),charts.chart_q4(bills),charts.chart_q5(df,r)]
    assert all(len(f.axes)==1 for f in figs)
    import matplotlib.pyplot as plt
    for f in figs: plt.close(f)

def test_weekday_weekend_values(sales):
    assert redesign.weekday_weekend(sales)=={'Weekday':40446,'Weekend':48236}

def test_monthly_items_may_ratio(sales):
    m=redesign.monthly_items(sales); assert int(m.loc['2025-05','Filter Coffee'])==110964
    assert round(m.loc['2025-05','Filter Coffee']/m.loc['2025-05','Cold Coffee'],2)==4.48

def test_city_share_order_and_chennai(sales):
    s=redesign.city_share(sales); assert s.index[0]=='Chennai' and s.iloc[0]==42.4

def test_accessibility_functions():
    assert redesign.relative_luminance('#FFFFFF')==1.0
    assert redesign.contrast_ratio('#000000','#FFFFFF')==21.0
    assert redesign.simulate_deuteranopia('#FFFFFF')=='#FFFFFF'
    assert redesign.colour_distance('#000000','#FFFFFF')==441.7

def test_redesign_figures_are_single_axes(sales):
    fs=[redesign.fix_chart1(redesign.weekday_weekend(sales)),redesign.fix_chart2(redesign.monthly_items(sales)),redesign.fix_chart3(redesign.city_share(sales))]
    assert all(len(f.axes)==1 for f in fs)
    import matplotlib.pyplot as plt
    for f in fs: plt.close(f)

def test_dashboard_panel_data_shapes(sales,bills):
    m,c,h=dashboard.panel_data(sales,bills); assert int(m.sum())==124582860
    assert h.shape==(7,17) and int(h.values.sum())==6000

def test_dashboard_figure_has_27_traces_and_9_buttons(sales,bills):
    f=dashboard.build_dashboard(sales,bills); assert len(f.data)==27
    assert len(f.layout.updatemenus[0].buttons)==9

def test_dashboard_writer_uses_tmp_path(sales,bills,tmp_path):
    p=dashboard.write_dashboard(dashboard.build_dashboard(sales,bills),str(tmp_path/'index.html'))
    assert (tmp_path/'index.html').exists() and p.endswith('index.html')

def test_story_mix_and_chart(sales):
    mix=story.monthly_mix(sales); assert mix.loc['2025-05','Cold Coffee']==19.5
    f=story.story_chart(mix); assert len(f.axes)==1 and len(f.axes[0].lines)==5
    import matplotlib.pyplot as plt; plt.close(f)

def test_nice_ceiling_rejects_nonpositive():
    with pytest.raises(ValueError): viz_utils.nice_ceiling(0)


def test_chart_q1_plots_monthly_revenue_in_lakh_and_starts_at_zero():
    import matplotlib.pyplot as plt
    from charts import chart_q1, monthly_revenue, load_sales
    fig = chart_q1(monthly_revenue(load_sales()))
    ax = fig.axes[0]
    assert len(ax.lines) == 1
    assert len(ax.lines[0].get_ydata()) == 12
    assert max(ax.lines[0].get_ydata()) == pytest.approx(114.5125)
    assert ax.get_ylim()[0] == 0
    assert ax.get_ylabel() == "Revenue (₹ lakh)"
    plt.close(fig)
