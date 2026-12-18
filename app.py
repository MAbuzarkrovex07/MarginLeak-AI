import io, os
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="MarginLeak AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
.stApp{background:radial-gradient(circle at 85% 0%,#301923 0%,#151419 42%,#101014 85%);color:#f3eee6}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.block-container{max-width:1400px;padding-top:2rem}
h1,h2,h3{color:#f3eee6!important}
h1{font-family:'Playfair Display',serif!important}
[data-testid="stSidebar"]{background:#17151a;border-right:1px solid #55402d}
[data-testid="stMetric"]{background:linear-gradient(145deg,#28232a,#1b1a20);border:1px solid #665039;border-radius:14px;padding:16px}
[data-testid="stMetricLabel"]{color:#c2b8aa!important}
[data-testid="stMetricValue"]{color:#e7c995!important}
.stButton>button,.stDownloadButton>button{background:#78394a;color:white;border:1px solid #a66c70;border-radius:9px;font-weight:700}
.stButton>button:hover,.stDownloadButton>button:hover{background:#914b5c;color:white;border-color:#d2b47a}
div[data-testid="stFileUploader"]{background:#1b1a20;border:1px dashed #a17c4d;border-radius:12px;padding:10px}
div[data-testid="stDataFrame"]{border:1px solid #55402d;border-radius:10px}
.hero{padding:24px;border:1px solid #665039;border-radius:18px;background:linear-gradient(110deg,#452431,#211e25 65%,#30271f);margin-bottom:20px}
.kicker{color:#d2b47a;text-transform:uppercase;letter-spacing:2px;font-size:11px;font-weight:700}
</style>
""", unsafe_allow_html=True)

def template_bytes():
    sales = pd.DataFrame([
        {"date":"2026-12-01","product":"Product A","quantity":10,"unit_selling_price":650,"unit_cost":500},
        {"date":"2026-12-02","product":"Product B","quantity":5,"unit_selling_price":850,"unit_cost":800},
        {"date":"2026-12-03","product":"Product C","quantity":8,"unit_selling_price":350,"unit_cost":400},
    ])
    expenses = pd.DataFrame([
        {"date":"2026-12-01","category":"Rent","description":"Shop rent","amount":15000,"supplier":"Landlord"},
        {"date":"2026-12-02","category":"Utilities","description":"Electricity bill","amount":5000,"supplier":"Electric company"},
        {"date":"2026-12-03","category":"Transport","description":"Delivery","amount":1200,"supplier":"Local transport"},
    ])
    b=io.BytesIO()
    with pd.ExcelWriter(b,engine="openpyxl") as w:
        sales.to_excel(w,index=False,sheet_name="Sales")
        expenses.to_excel(w,index=False,sheet_name="Expenses")
    return b.getvalue()

def norm(df):
    df=df.copy()
    df.columns=[str(c).strip().lower().replace(" ","_") for c in df.columns]
    return df

def num(df, cols):
    for c in cols:
        if c in df.columns: df[c]=pd.to_numeric(df[c],errors="coerce").fillna(0)
    return df

with st.sidebar:
    st.markdown('<div class="kicker">Business intelligence</div>',unsafe_allow_html=True)
    st.title("MarginLeak AI")
    st.caption("Find the Leak. Protect Your Profit.")
    page=st.radio("WORKSPACE",["Overview","Products","Expenses","AI Insights"])
    st.divider()
    st.caption("Financial review workspace • MVP 2.0")

st.markdown("""
<div class="hero">
<div class="kicker">Financial clarity for growing businesses</div>
<h1 style="margin:8px 0">See where your profit goes.</h1>
<p style="color:#c9c0b5;margin:0">Turn sales and expense records into clear business insights.</p>
</div>
""",unsafe_allow_html=True)

c1,c2=st.columns([3,1])
with c1:
    st.subheader("Upload business records")
    st.caption("Excel workbook with Sales and Expenses sheets, or a sales CSV.")
with c2:
    st.download_button("↓ Download Excel template",template_bytes(),"MarginLeak_sample_template.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
uploaded=st.file_uploader("Choose Excel (.xlsx) or sales CSV (.csv)",type=["xlsx","csv"])

if not uploaded:
    a,b,c=st.columns(3)
    a.metric("01  Data intake","Excel / CSV")
    b.metric("02  Analysis","Pandas")
    c.metric("03  Intelligence","Groq AI")
    st.info("Download the sample template, enter business records, then upload it here.")
    st.stop()

sales=pd.DataFrame(); expenses=pd.DataFrame()
try:
    if uploaded.name.lower().endswith(".xlsx"):
        x=pd.ExcelFile(uploaded); sheets={s.lower():s for s in x.sheet_names}
        if "sales" in sheets: sales=pd.read_excel(x,sheet_name=sheets["sales"])
        if "expenses" in sheets: expenses=pd.read_excel(x,sheet_name=sheets["expenses"])
    else: sales=pd.read_csv(uploaded)
    if not sales.empty:
        sales=norm(sales)
        needed=["product","quantity","unit_selling_price","unit_cost"]
        missing=[c for c in needed if c not in sales.columns]
        if missing:
            st.error("Sales sheet is missing: "+", ".join(missing)); sales=pd.DataFrame()
        else:
            sales=num(sales,["quantity","unit_selling_price","unit_cost"])
            sales["sales_amount"]=sales.quantity*sales.unit_selling_price
            sales["product_cost"]=sales.quantity*sales.unit_cost
            sales["gross_profit"]=sales.sales_amount-sales.product_cost
            sales["gross_margin_pct"]=sales.apply(lambda r:r.gross_profit/r.sales_amount*100 if r.sales_amount else 0,axis=1)
    if not expenses.empty:
        expenses=norm(expenses)
        if "amount" not in expenses.columns:
            st.warning("Expenses sheet needs an amount column."); expenses=pd.DataFrame()
        else:
            expenses=num(expenses,["amount"])
            if "category" not in expenses: expenses["category"]="Uncategorized"
            for col in ["date","description","supplier"]:
                if col not in expenses: expenses[col]=""
except Exception as e:
    st.error(f"Could not read file: {e}")
    st.stop()

if sales.empty and expenses.empty:
    st.warning("No usable data found. Check the workbook sheets and column names.")
    st.stop()

sales_total=float(sales.sales_amount.sum()) if not sales.empty else 0
cost_total=float(sales.product_cost.sum()) if not sales.empty else 0
gross=float(sales.gross_profit.sum()) if not sales.empty else 0
expense_total=float(expenses.amount.sum()) if not expenses.empty else 0
net=gross-expense_total
margin=gross/sales_total*100 if sales_total else 0

products=(sales.groupby("product",as_index=False).agg(quantity=("quantity","sum"),sales=("sales_amount","sum"),product_cost=("product_cost","sum"),gross_profit=("gross_profit","sum"))) if not sales.empty else pd.DataFrame()
if not products.empty:
    products["gross_margin_pct"]=products.apply(lambda r:r.gross_profit/r.sales*100 if r.sales else 0,axis=1)
expense_summary=expenses.groupby("category",as_index=False).amount.sum().sort_values("amount",ascending=False) if not expenses.empty else pd.DataFrame()

if page=="Overview":
    st.markdown('<div class="kicker">Executive snapshot</div>',unsafe_allow_html=True)
    st.subheader("Your business at a glance")
    m=st.columns(4)
    m[0].metric("Total sales",f"{sales_total:,.2f}")
    m[1].metric("Product costs",f"{cost_total:,.2f}")
    m[2].metric("Gross profit",f"{gross:,.2f}")
    m[3].metric("Listed expenses",f"{expense_total:,.2f}")
    if not sales.empty and not expenses.empty: st.metric("Profit after listed expenses",f"{net:,.2f}")
    elif not sales.empty: st.metric("Gross margin",f"{margin:.1f}%")
    x,y=st.columns([1.4,1])
    with x:
        st.subheader("Product performance")
        if not products.empty:
            fig=px.bar(products,x="product",y="gross_profit",color="gross_profit",color_continuous_scale=["#9b5360","#c9a96e","#71947e"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False,margin=dict(l=5,r=5,t=15,b=5))
            st.plotly_chart(fig,use_container_width=True)
    with y:
        st.subheader("Items to review")
        losses=products[products.gross_profit<0] if not products.empty else pd.DataFrame()
        if not losses.empty:
            for _,r in losses.iterrows(): st.warning(f"{r['product']} has negative gross profit ({r['gross_profit']:,.2f}). Check its cost and selling price.")
        else: st.success("No negative gross-profit products found.")
        if not expense_summary.empty: st.caption(f"Largest expense category: **{expense_summary.iloc[0].category}**")
        st.caption("Flags are review signals, not proof of wrongdoing.")
elif page=="Products":
    st.markdown('<div class="kicker">Product intelligence</div>',unsafe_allow_html=True)
    st.subheader("Which products protect your margin?")
    if products.empty: st.info("No product data available.")
    else:
        st.dataframe(products,use_container_width=True,hide_index=True)
        fig=px.bar(products.sort_values("gross_profit"),x="gross_profit",y="product",orientation="h",color="gross_profit",color_continuous_scale=["#9b5360","#c9a96e","#71947e"])
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
elif page=="Expenses":
    st.markdown('<div class="kicker">Expense intelligence</div>',unsafe_allow_html=True)
    st.subheader("Understand where your money goes")
    if expenses.empty: st.info("No Expenses sheet found.")
    else:
        st.metric("Total listed expenses",f"{expense_total:,.2f}")
        fig=px.bar(expense_summary,x="category",y="amount",color="amount",color_continuous_scale=["#78394a","#c9a96e"])
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(expenses,use_container_width=True,hide_index=True)
        dupcols=[c for c in ["date","category","description","amount","supplier"] if c in expenses.columns]
        dup=expenses[expenses.duplicated(subset=dupcols,keep=False)] if dupcols else pd.DataFrame()
        if not dup.empty:
            st.warning("Possible identical expense rows. Review manually; matching rows do not prove duplicate payments.")
            st.dataframe(dup,use_container_width=True,hide_index=True)
else:
    st.markdown('<div class="kicker">AI business analyst</div>',unsafe_allow_html=True)
    st.subheader("Turn numbers into practical next steps")
    key=None
    try: key=st.secrets.get("GROQ_API_KEY")
    except Exception: key=os.getenv("GROQ_API_KEY")
    if not key: st.warning("Add GROQ_API_KEY in Streamlit app Settings → Secrets.")
    elif st.button("Generate AI business review",type="primary"):
        try:
            from groq import Groq
            facts={"sales":sales_total,"product_costs":cost_total,"gross_profit":gross,"gross_margin_percent":round(margin,2),"listed_expenses":expense_total,"profit_after_listed_expenses":net if not sales.empty and not expenses.empty else None,"products":products.to_dict("records") if not products.empty else [],"expenses_by_category":expense_summary.to_dict("records") if not expense_summary.empty else []}
            with st.spinner("Reviewing your figures..."):
                result=Groq(api_key=key).chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role":"system","content":"You are a careful small-business financial assistant. Use only supplied figures; do not invent numbers. Explain potential issues as things to review, not proof of fraud. Give concise practical recommendations and mention missing data."},
                        {"role":"user","content":"Review these business results:\n"+str(facts)}
                    ],temperature=0.2)
            st.markdown(result.choices[0].message.content)
        except Exception as e: st.error(f"AI request failed: {e}")

st.divider()
st.caption("MarginLeak AI • Dashboard redesign • Verify source records before making business decisions.")
