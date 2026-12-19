import io
import os
import json
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="MarginLeak AI", page_icon="📊", layout="wide")

# -------------------- Language --------------------
LANG = st.sidebar if False else None
if "language" not in st.session_state:
    st.session_state.language = "English"

def tr(en, ur):
    return en if st.session_state.language == "English" else ur

# -------------------- Bright visual theme --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
.stApp {
  background: linear-gradient(135deg,#f5f8ff 0%,#edf7ff 48%,#f5f2ff 100%);
  color:#17233b;
}
html,body,[class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {max-width:1450px;padding-top:1.5rem;padding-bottom:2rem;}
h1,h2,h3,p,label {color:#17233b;}
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#142b55 0%,#203d72 100%);
}
[data-testid="stSidebar"] * {color:#ffffff !important;}
[data-testid="stMetric"] {
  background:linear-gradient(135deg,#ffffff,#eef5ff);
  border:1px solid #c8d9f4;border-radius:16px;padding:16px;
  box-shadow:0 5px 18px rgba(35,75,130,.07);
}
[data-testid="stMetricLabel"] {color:#4b6080!important;}
[data-testid="stMetricValue"] {color:#173d79!important;font-weight:800;}
.stButton>button,.stDownloadButton>button {
  background:linear-gradient(90deg,#2366d1,#6548d9);color:white;
  border:0;border-radius:10px;font-weight:700;min-height:42px;
}
.stButton>button:hover,.stDownloadButton>button:hover {
  background:linear-gradient(90deg,#174da8,#4b32b5);color:white;
}
div[data-testid="stFileUploader"] {
  background:#ffffff;border:1px dashed #5488d8;border-radius:14px;padding:12px;
}
div[data-testid="stDataFrame"] {border:1px solid #d3e0f2;border-radius:12px;}
.hero {
  padding:25px;border-radius:20px;
  background:linear-gradient(110deg,#dceaff,#e8e4ff 60%,#d8f5f1);
  border:1px solid #c1d6f3;margin-bottom:20px;
}
.kicker {color:#315eb0;text-transform:uppercase;letter-spacing:1.5px;font-size:11px;font-weight:800;}
div[data-testid="stAlert"] {border-radius:12px;}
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
        if c in df.columns:
            df[c]=pd.to_numeric(df[c],errors="coerce").fillna(0)
    return df

# -------------------- Sidebar --------------------
with st.sidebar:
    st.markdown('<div class="kicker" style="color:#b9d5ff!important">BUSINESS INTELLIGENCE</div>',unsafe_allow_html=True)
    st.title("MarginLeak AI")
    st.caption("Find the Leak. Protect Your Profit.")
    st.selectbox(
        "🌐 Language / زبان",
        ["English","اردو"],
        key="language",
        help="Choose the language for the app interface."
    )
    pages = ["Overview","Products","Expenses","AI Insights"] if st.session_state.language=="English" else ["خلاصہ","مصنوعات","اخراجات","AI تجزیہ"]
    page_choice = st.radio(tr("WORKSPACE","ورک اسپیس"), pages)
    page_map = dict(zip(pages,["Overview","Products","Expenses","AI Insights"]))
    page = page_map[page_choice]
    st.divider()
    st.caption(tr("Financial review workspace • MVP","مالیاتی جائزہ • ابتدائی ورژن"))

st.markdown(f"""
<div class="hero">
<div class="kicker">{tr("FINANCIAL CLARITY FOR GROWING BUSINESSES","ترقی کرتے کاروبار کے لیے مالی وضاحت")}</div>
<h1 style="margin:8px 0;color:#173d79!important">{tr("See where your profit goes.","دیکھیں آپ کا منافع کہاں خرچ ہو رہا ہے۔")}</h1>
<p style="color:#405777;margin:0">{tr("Turn sales and expense records into clear business insights.","فروخت اور اخراجات کے ریکارڈ کو آسان کاروباری معلومات میں بدلیں۔")}</p>
</div>
""",unsafe_allow_html=True)

c1,c2=st.columns([3,1])
with c1:
    st.subheader(tr("Upload business records","کاروباری ریکارڈ اپ لوڈ کریں"))
    st.caption(tr("Upload an Excel workbook with Sales and Expenses sheets, or a sales CSV.","Sales اور Expenses شیٹس والی Excel فائل یا Sales کی CSV فائل اپ لوڈ کریں۔"))
with c2:
    st.download_button(
        tr("↓ Download Excel template","↓ Excel ٹیمپلیٹ ڈاؤن لوڈ کریں"),
        template_bytes(),"MarginLeak_sample_template.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )
uploaded=st.file_uploader(
    tr("Choose Excel (.xlsx) or sales CSV (.csv)","Excel (.xlsx) یا Sales CSV (.csv) منتخب کریں"),
    type=["xlsx","csv"]
)

if not uploaded:
    a,b,c=st.columns(3)
    a.metric(tr("01  Data intake","01  ڈیٹا"),"Excel / CSV")
    b.metric(tr("02  Analysis","02  تجزیہ"),"Pandas")
    c.metric(tr("03  Intelligence","03  AI"),"Groq AI")
    st.info(tr("Download the sample template, enter business records, then upload it here.","نمونہ ٹیمپلیٹ ڈاؤن لوڈ کریں، کاروباری ریکارڈ درج کریں، پھر یہاں اپ لوڈ کریں۔"))
    st.stop()

sales=pd.DataFrame()
expenses=pd.DataFrame()
try:
    if uploaded.name.lower().endswith(".xlsx"):
        x=pd.ExcelFile(uploaded)
        sheets={s.lower():s for s in x.sheet_names}
        if "sales" in sheets:
            sales=pd.read_excel(x,sheet_name=sheets["sales"])
        if "expenses" in sheets:
            expenses=pd.read_excel(x,sheet_name=sheets["expenses"])
    else:
        sales=pd.read_csv(uploaded)

    if not sales.empty:
        sales=norm(sales)
        needed=["product","quantity","unit_selling_price","unit_cost"]
        missing=[c for c in needed if c not in sales.columns]
        if missing:
            st.error(tr("Sales sheet is missing: ","Sales شیٹ میں یہ کالم موجود نہیں: ")+", ".join(missing))
            sales=pd.DataFrame()
        else:
            sales=num(sales,["quantity","unit_selling_price","unit_cost"])
            sales["sales_amount"]=sales.quantity*sales.unit_selling_price
            sales["product_cost"]=sales.quantity*sales.unit_cost
            sales["gross_profit"]=sales.sales_amount-sales.product_cost
            sales["gross_margin_pct"]=sales.apply(
                lambda r:r.gross_profit/r.sales_amount*100 if r.sales_amount else 0,axis=1
            )
    if not expenses.empty:
        expenses=norm(expenses)
        if "amount" not in expenses.columns:
            st.warning(tr("Expenses sheet needs an amount column.","Expenses شیٹ میں amount کالم ضروری ہے۔"))
            expenses=pd.DataFrame()
        else:
            expenses=num(expenses,["amount"])
            if "category" not in expenses:
                expenses["category"]="Uncategorized"
            for col in ["date","description","supplier"]:
                if col not in expenses:
                    expenses[col]=""
except Exception as e:
    st.error(tr("Could not read file: ","فائل نہیں پڑھی جا سکی: ")+str(e))
    st.stop()

if sales.empty and expenses.empty:
    st.warning(tr("No usable data found. Check the workbook sheets and column names.","قابلِ استعمال ڈیٹا نہیں ملا۔ شیٹس اور کالم کے نام چیک کریں۔"))
    st.stop()

sales_total=float(sales.sales_amount.sum()) if not sales.empty else 0.0
cost_total=float(sales.product_cost.sum()) if not sales.empty else 0.0
gross=float(sales.gross_profit.sum()) if not sales.empty else 0.0
expense_total=float(expenses.amount.sum()) if not expenses.empty else 0.0
net=gross-expense_total
margin=gross/sales_total*100 if sales_total else 0.0

products=(sales.groupby("product",as_index=False).agg(
    quantity=("quantity","sum"),sales=("sales_amount","sum"),
    product_cost=("product_cost","sum"),gross_profit=("gross_profit","sum")
)) if not sales.empty else pd.DataFrame()
if not products.empty:
    products["gross_margin_pct"]=products.apply(
        lambda r:r.gross_profit/r.sales*100 if r.sales else 0,axis=1
    )
expense_summary=(
    expenses.groupby("category",as_index=False).amount.sum().sort_values("amount",ascending=False)
) if not expenses.empty else pd.DataFrame()

# Expense review calculations
expense_ratio=(expense_total/sales_total*100) if sales_total else None
expense_outliers=pd.DataFrame()
if not expenses.empty and len(expenses)>=4:
    q1=expenses["amount"].quantile(.25)
    q3=expenses["amount"].quantile(.75)
    iqr=q3-q1
    upper=q3+1.5*iqr
    if iqr>0:
        expense_outliers=expenses[expenses["amount"]>upper].copy()

# -------------------- Overview --------------------
if page=="Overview":
    st.markdown(f'<div class="kicker">{tr("EXECUTIVE SNAPSHOT","کاروباری خلاصہ")}</div>',unsafe_allow_html=True)
    st.subheader(tr("Your business at a glance","آپ کے کاروبار کی ایک نظر میں صورتحال"))
    m=st.columns(4)
    m[0].metric(tr("Total sales","کل فروخت"),f"{sales_total:,.2f}")
    m[1].metric(tr("Product costs","مصنوعات کی لاگت"),f"{cost_total:,.2f}")
    m[2].metric(tr("Gross profit","مجموعی منافع"),f"{gross:,.2f}")
    m[3].metric(tr("Listed expenses","درج شدہ اخراجات"),f"{expense_total:,.2f}")
    if not sales.empty and not expenses.empty:
        st.metric(tr("Profit after listed expenses","درج شدہ اخراجات کے بعد منافع"),f"{net:,.2f}")
        st.caption(tr("This is based only on expenses included in the uploaded file; missing costs are not included.","یہ صرف اپ لوڈ کی گئی فائل کے اخراجات پر مبنی ہے؛ غیر درج شدہ اخراجات شامل نہیں۔"))
    elif not sales.empty:
        st.metric(tr("Gross margin","مجموعی منافع کا تناسب"),f"{margin:.1f}%")
    x,y=st.columns([1.4,1])
    with x:
        st.subheader(tr("Product performance","مصنوعات کی کارکردگی"))
        if not products.empty:
            fig=px.bar(products,x="product",y="gross_profit",color="gross_profit",
                color_continuous_scale=["#ef6678","#f4bd4f","#22a88a"])
            fig.update_layout(template="plotly_white",paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False,margin=dict(l=5,r=5,t=15,b=5))
            st.plotly_chart(fig,use_container_width=True)
    with y:
        st.subheader(tr("Items to review","جائزے کے لیے نکات"))
        losses=products[products.gross_profit<0] if not products.empty else pd.DataFrame()
        if not losses.empty:
            for _,r in losses.iterrows():
                st.warning(tr("Negative gross profit: ","منفی مجموعی منافع: ")+f"{r['product']} ({r['gross_profit']:,.2f})")
        else:
            st.success(tr("No negative gross-profit products found.","کسی پروڈکٹ کا مجموعی منافع منفی نہیں ملا۔"))
        if not expense_summary.empty:
            st.info(tr("Largest expense category: ","سب سے زیادہ اخراجات کی قسم: ")+f"**{expense_summary.iloc[0].category}**")
        if expense_ratio is not None:
            st.caption(tr("Expenses are ","اخراجات فروخت کا ")+f"{expense_ratio:.1f}%"+tr(" of sales. Review this against your own business target."," ہیں۔ اسے اپنے کاروباری ہدف سے موازنہ کریں۔"))
        st.caption(tr("Flags are review signals, not proof of wrongdoing.","یہ صرف جائزے کے اشارے ہیں، کسی غلط کام کا ثبوت نہیں۔"))

# -------------------- Products --------------------
elif page=="Products":
    st.markdown(f'<div class="kicker">{tr("PRODUCT INTELLIGENCE","مصنوعات کا تجزیہ")}</div>',unsafe_allow_html=True)
    st.subheader(tr("Which products protect your margin?","کون سی مصنوعات منافع برقرار رکھتی ہیں؟"))
    if products.empty:
        st.info(tr("No product data available.","مصنوعات کا ڈیٹا موجود نہیں۔"))
    else:
        low_margin_limit=st.slider(tr("Flag products below this gross margin (%)","اس حد سے کم منافع والے پروڈکٹس دکھائیں (%)"),0,50,10)
        low=products[(products.gross_margin_pct>=0)&(products.gross_margin_pct<low_margin_limit)]
        if not low.empty:
            st.warning(tr("Low-margin products to review: ","کم منافع والی مصنوعات کا جائزہ لیں: ")+", ".join(low.product.astype(str).tolist()))
        st.dataframe(products,use_container_width=True,hide_index=True)
        fig=px.bar(products.sort_values("gross_profit"),x="gross_profit",y="product",
            orientation="h",color="gross_profit",color_continuous_scale=["#ef6678","#f4bd4f","#22a88a"])
        fig.update_layout(template="plotly_white",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)

# -------------------- Expenses --------------------
elif page=="Expenses":
    st.markdown(f'<div class="kicker">{tr("EXPENSE INTELLIGENCE","اخراجات کا تجزیہ")}</div>',unsafe_allow_html=True)
    st.subheader(tr("Understand where your money goes","سمجھیں آپ کا پیسہ کہاں خرچ ہوتا ہے"))
    if expenses.empty:
        st.info(tr("No Expenses sheet found.","Expenses شیٹ نہیں ملی۔"))
    else:
        st.metric(tr("Total listed expenses","کل درج شدہ اخراجات"),f"{expense_total:,.2f}")
        e1,e2=st.columns(2)
        with e1:
            st.metric(tr("Expenses as % of sales","فروخت کے مقابلے اخراجات"),f"{expense_ratio:.1f}%" if expense_ratio is not None else tr("Sales data missing","فروخت کا ڈیٹا موجود نہیں"))
        with e2:
            st.metric(tr("Expense categories","اخراجات کی اقسام"),str(expense_summary.shape[0]))
        if expense_ratio is not None:
            target=st.slider(tr("Your expense-to-sales review threshold (%)","اخراجات بمقابلہ فروخت جائزہ حد (%)"),5,100,30)
            if expense_ratio>target:
                st.warning(tr("Expenses exceed your selected review threshold. Check whether all listed expenses are necessary and whether any sales data is missing.","اخراجات آپ کی منتخب کردہ جائزہ حد سے زیادہ ہیں۔ اخراجات اور فروخت کے ریکارڈ کا جائزہ لیں۔"))
            else:
                st.success(tr("Expense-to-sales ratio is within your selected review threshold.","اخراجات کا تناسب آپ کی منتخب کردہ حد کے اندر ہے۔"))
        st.subheader(tr("Spending by category","قسم کے لحاظ سے اخراجات"))
        fig=px.bar(expense_summary,x="category",y="amount",color="amount",
            color_continuous_scale=["#6b9cf0","#7c62df","#ed8a5a"])
        fig.update_layout(template="plotly_white",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
        if not expense_summary.empty:
            top=expense_summary.iloc[0]
            st.info(tr("Highest spending category: ","سب سے زیادہ اخراجات کی قسم: ")+f"{top.category} — {top.amount:,.2f}")
        st.subheader(tr("Unusually large expense entries","غیر معمولی طور پر بڑی اخراجات کی انٹریز"))
        if len(expenses)<4:
            st.caption(tr("At least 4 expense rows are needed for the outlier check.","غیر معمولی اخراجات کی جانچ کے لیے کم از کم 4 انٹریز ضروری ہیں۔"))
        elif expense_outliers.empty:
            st.success(tr("No unusually large entries were flagged by the statistical check.","اعدادوشمار کی جانچ میں کوئی غیر معمولی بڑی انٹری نہیں ملی۔"))
        else:
            st.warning(tr("These entries are statistically higher than the usual range. Review them; this does not mean they are wrong.","یہ انٹریز عام حد سے زیادہ ہیں۔ ان کا جائزہ لیں؛ اس کا مطلب یہ نہیں کہ یہ غلط ہیں۔"))
            st.dataframe(expense_outliers,use_container_width=True,hide_index=True)
        dupcols=[c for c in ["date","category","description","amount","supplier"] if c in expenses.columns]
        dup=expenses[expenses.duplicated(subset=dupcols,keep=False)] if dupcols else pd.DataFrame()
        st.subheader(tr("Possible duplicate entries","ممکنہ ڈپلیکیٹ انٹریز"))
        if not dup.empty:
            st.warning(tr("Matching expense rows found. Review manually; matching rows do not prove duplicate payments.","ملتی جلتی اخراجات کی انٹریز ملیں۔ خود جائزہ لیں؛ یہ ڈپلیکیٹ ادائیگی کا ثبوت نہیں۔"))
            st.dataframe(dup,use_container_width=True,hide_index=True)
        else:
            st.success(tr("No identical expense rows found.","ایک جیسی اخراجات کی انٹریز نہیں ملیں۔"))
        st.subheader(tr("All expense records","تمام اخراجات کا ریکارڈ"))
        st.dataframe(expenses,use_container_width=True,hide_index=True)

# -------------------- AI Insights --------------------
else:
    st.markdown(f'<div class="kicker">{tr("AI BUSINESS ANALYST","AI کاروباری تجزیہ کار")}</div>',unsafe_allow_html=True)
    st.subheader(tr("Turn numbers into practical next steps","اعدادوشمار کو عملی تجاویز میں بدلیں"))
    key=None
    try:
        key=st.secrets.get("GROQ_API_KEY")
    except Exception:
        key=os.getenv("GROQ_API_KEY")
    if not key:
        st.warning(tr("Add GROQ_API_KEY in Streamlit app Settings → Secrets.","Streamlit Settings → Secrets میں GROQ_API_KEY شامل کریں۔"))
    elif st.button(tr("Generate AI business review","AI کاروباری جائزہ تیار کریں"),type="primary"):
        try:
            from groq import Groq
            facts={
                "sales":sales_total,"product_costs":cost_total,"gross_profit":gross,
                "gross_margin_percent":round(margin,2),"listed_expenses":expense_total,
                "expense_to_sales_percent":round(expense_ratio,2) if expense_ratio is not None else None,
                "profit_after_listed_expenses":net if not sales.empty and not expenses.empty else None,
                "products":products.to_dict("records") if not products.empty else [],
                "expenses_by_category":expense_summary.to_dict("records") if not expense_summary.empty else [],
                "unusually_large_expenses":expense_outliers.to_dict("records") if not expense_outliers.empty else []
            }
            language_instruction=("Answer in clear, simple English." if st.session_state.language=="English"
                                  else "Answer in clear, simple Urdu. Keep product names and financial terms understandable.")
            with st.spinner(tr("Reviewing your figures...","آپ کے اعدادوشمار کا جائزہ لیا جا رہا ہے...")):
                result=Groq(api_key=key).chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role":"system","content":"You are a careful small-business financial assistant. Use only supplied figures; do not invent numbers. Explain potential issues as things to review, not proof of fraud. Give concise practical recommendations and mention missing data. "+language_instruction},
                        {"role":"user","content":"Review these business results:\n"+json.dumps(facts,default=str)}
                    ],
                    temperature=0.2
                )
            st.markdown(result.choices[0].message.content)
        except Exception as e:
            st.error(tr("AI request failed: ","AI درخواست ناکام ہوئی: ")+str(e))

st.divider()
st.caption("MarginLeak AI • Financial analysis support • Verify source records before making business decisions.")
