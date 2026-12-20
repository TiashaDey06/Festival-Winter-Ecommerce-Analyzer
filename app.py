import os
import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st

XMAS = ["#D42426", "#F4C430", "#2E8B57", "#A8C3D6"]
pio.templates["plotly_dark"].layout.update(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#F8F9FA"), colorway=XMAS)
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = XMAS

st.set_page_config(page_title="Festive & Winter Retail Analyzer", layout="wide")
D = "data/results/"

st.markdown("""
<style>
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:1;opacity:.7;
background-image:radial-gradient(3px 3px at 20px 30px,#fff,transparent),
radial-gradient(2px 2px at 120px 80px,#fff,transparent),
radial-gradient(3px 3px at 220px 150px,#fff,transparent),
radial-gradient(2px 2px at 320px 40px,#fff,transparent),
radial-gradient(3px 3px at 80px 200px,#fff,transparent);
background-size:350px 250px;animation:snowfall 12s linear infinite;}
@keyframes snowfall{from{background-position:0 0}to{background-position:40px 250px}}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load(name):
    p = f"{D}{name}.csv"
    return pd.read_csv(p) if os.path.exists(p) else None


kpi = load("e1_kpis")
mon = load("e2_monthly_trend")
win = load("e3_festive_window")
ctry = load("e4_top_countries")
prod = load("p1_top_festive_products")
ret = load("p2_most_returned_products")
rep = load("r2_repeat_rate")
back = load("r3_festive_customers_came_back")
conc = load("i1_customer_concentration")

if kpi is None or mon is None:
    st.error("Result files not found. Check that data/results/ contains the CSV files.")
    st.stop()

mon["YearMonth"] = mon["YearMonth"].astype(str)
if win is not None:
    win["Year"] = win["Year"].astype(str)

st.title("🎄 Festive & Winter E-Commerce Revenue, Return & Retention Analyzer ❄️")
st.caption("Online Retail II (UK gift retailer), Dec 2009 to 9 Dec 2011. Amounts in GBP. December 2011 is incomplete.")

st.sidebar.title("🎄 Winter Retail")
page = st.sidebar.radio("Navigate", ["Executive Overview", "Product & Returns",
                                     "Customer Retention", "Insights & Recommendations"])
st.sidebar.divider()
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Years (monthly trend)", ["2009", "2010", "2011"],
                               default=["2009", "2010", "2011"])
topn = st.sidebar.slider("Top N products", 5, 15, 10)

k = kpi.iloc[0]

if page == "Executive Overview":
    c = st.columns(5)
    c[0].metric("Gross sales", f"£{k.gross_sales:,.0f}")
    c[1].metric("Net revenue", f"£{k.net_revenue:,.0f}")
    c[2].metric("Orders", f"{k.orders:,.0f}")
    c[3].metric("Avg order value", f"£{k.avg_order_value:,.2f}")
    c[4].metric("Return rate", f"{k.return_rate_pct}%")

    m = mon[mon.YearMonth.str[:4].isin(years)].copy()
    m["Season"] = m.YearMonth.str[5:].isin(["11", "12"]).map(
        {True: "Festive (Nov-Dec)", False: "Normal"})
    fig = px.bar(m, x="YearMonth", y="gross_sales", color="Season",
                 title="Monthly gross sales (£)",
                 color_discrete_map={"Festive (Nov-Dec)": "#D42426", "Normal": "#A8C3D6"})
    st.plotly_chart(fig)

    a, b = st.columns(2)
    if win is not None:
        a.plotly_chart(px.bar(win, x="Year", y="gross_sales",
                              title="Festive window sales, 1 Nov to 9 Dec (£)"))
    if ctry is not None:
        b.plotly_chart(px.bar(ctry, x="Country", y="net_revenue",
                              title="Top 10 countries by net revenue (£)"))
    st.caption("2009 shows December only, because the data starts on 1 Dec 2009.")

elif page == "Product & Returns":
    a, b = st.columns(2)
    if prod is not None:
        a.plotly_chart(px.bar(prod.head(topn).iloc[::-1], x="festive_revenue", y="Description",
                              orientation="h", title="Top products in festive months (£)"))
    if ret is not None:
        b.plotly_chart(px.bar(ret.head(topn).iloc[::-1], x="return_rate_pct", y="Description",
                              orientation="h",
                              title="Highest return rate (%), products with 100+ units sold"))
    st.plotly_chart(px.line(mon, x="YearMonth", y="return_rate_pct",
                            title="Return rate by month (%)"))

elif page == "Customer Retention":
    if rep is not None:
        r = rep.iloc[0]
        c = st.columns(3)
        c[0].metric("Customers with an ID", f"{r.customers:,.0f}")
        c[1].metric("Repeat customers", f"{r.repeat_customers:,.0f}")
        c[2].metric("Repeat rate", f"{r.repeat_pct}%")
    if back is not None:
        x = back.iloc[0]
        st.subheader("Did new festive customers come back?")
        c = st.columns(3)
        c[0].metric("New customers Nov-Dec 2010", f"{x.new_festive_customers:,.0f}")
        c[1].metric("Bought again Jan-Mar 2011", f"{x.came_back_jan_mar:,.0f}")
        c[2].metric("Came back", f"{x.came_back_pct}%")
    st.caption("Retention uses only rows with a customer ID and excludes returns.")

elif page == "Insights & Recommendations":
    mm = mon[mon.YearMonth != "2011-12"].copy()
    mm["fest"] = mm.YearMonth.str[5:].isin(["11", "12"])
    fest = mm[mm.fest].gross_sales.mean()
    norm = mm[~mm.fest].gross_sales.mean()
    rep_pct = rep.iloc[0].repeat_pct if rep is not None else "n/a"
    top10 = conc.iloc[0].top10pct_revenue_share if conc is not None else "n/a"
    st.markdown(f"""
### What the data says
- **Festive uplift:** Nov-Dec months average **£{fest:,.0f}** in gross sales vs **£{norm:,.0f}** in other months (**{100*(fest/norm-1):.0f}% higher**).
- **Returns:** the overall return rate is **{k.return_rate_pct}%**; the worst products are in the Product & Returns page.
- **Loyalty:** **{rep_pct}%** of identified customers bought more than once.
- **Concentration:** the top 10% of customers bring **{top10}%** of revenue.

### Recommendations for the shop owner
1. **Stock up early** on the top festive products before November, because that is when sales peak.
2. **Fix high-return items:** check descriptions, photos and quality for the products with the highest return rates.
3. **Win customers back:** email December buyers in January to February, since many do not return on their own.
4. **Protect the best customers:** a small group drives most revenue, so give them early access and loyalty rewards.
""")