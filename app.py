import io
import os
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="MarginLeak AI", page_icon="📊", layout="wide")

st.title("📊 MarginLeak AI")
st.caption("Find the Leak. Protect Your Profit.")
st.write("Upload your business records to review sales, product profitability and expenses.")

st.info(
    "This is an MVP (first working version). Findings are indicators for review, "
    "not proof of fraud or wrongdoing. Results depend on the quality of your data."
)

# ---------- Sample workbook ----------
def make_template():
    sales = pd.DataFrame([
        {"date": "2026-12-01", "product": "Product A", "quantity": 10, "unit_selling_price": 650, "unit_cost": 500},
        {"date": "2026-12-02", "product": "Product B", "quantity": 5, "unit_selling_price": 850, "unit_cost": 800},
        {"date": "2026-12-03", "product": "Product C", "quantity": 8, "unit_selling_price": 350, "unit_cost": 400},
    ])
    expenses = pd.DataFrame([
        {"date": "2026-12-01", "category": "Rent", "description": "Shop rent", "amount": 15000, "supplier": "Landlord"},
        {"date": "2026-12-02", "category": "Utilities", "description": "Electricity bill", "amount": 5000, "supplier": "Electric company"},
        {"date": "2026-12-03", "category": "Transport", "description": "Delivery", "amount": 1200, "supplier": "Local transport"},
    ])
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        sales.to_excel(writer, index=False, sheet_name="Sales")
        expenses.to_excel(writer, index=False, sheet_name="Expenses")
    return output.getvalue()

st.download_button(
    "⬇️ Download Sample Excel Template",
    data=make_template(),
    file_name="MarginLeak_sample_template.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

uploaded = st.file_uploader("Upload your Excel workbook (.xlsx) or sales CSV (.csv)", type=["xlsx", "csv"])

def clean_numeric(df, columns):
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df

def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    return df

sales = pd.DataFrame()
expenses = pd.DataFrame()
load_error = None

if uploaded is not None:
    try:
        if uploaded.name.lower().endswith(".xlsx"):
            workbook = pd.ExcelFile(uploaded)
            sheet_names = {s.lower(): s for s in workbook.sheet_names}
            if "sales" in sheet_names:
                sales = pd.read_excel(workbook, sheet_name=sheet_names["sales"])
            if "expenses" in sheet_names:
                expenses = pd.read_excel(workbook, sheet_name=sheet_names["expenses"])
        else:
            sales = pd.read_csv(uploaded)

        if not sales.empty:
            sales = normalize_columns(sales)
            required_sales = ["product", "quantity", "unit_selling_price", "unit_cost"]
            missing = [c for c in required_sales if c not in sales.columns]
            if missing:
                st.error("Sales data is missing these columns: " + ", ".join(missing))
                sales = pd.DataFrame()
            else:
                sales = clean_numeric(sales, ["quantity", "unit_selling_price", "unit_cost"])
                sales["sales_amount"] = sales["quantity"] * sales["unit_selling_price"]
                sales["product_cost"] = sales["quantity"] * sales["unit_cost"]
                sales["gross_profit"] = sales["sales_amount"] - sales["product_cost"]
                sales["gross_margin_pct"] = sales.apply(
                    lambda r: (r["gross_profit"] / r["sales_amount"] * 100) if r["sales_amount"] else 0,
                    axis=1
                )

        if not expenses.empty:
            expenses = normalize_columns(expenses)
            if "amount" not in expenses.columns:
                st.warning("Expenses sheet needs an 'amount' column. Expense analysis is unavailable.")
                expenses = pd.DataFrame()
            else:
                expenses = clean_numeric(expenses, ["amount"])
                if "category" not in expenses.columns:
                    expenses["category"] = "Uncategorized"
                if "description" not in expenses.columns:
                    expenses["description"] = ""
                if "supplier" not in expenses.columns:
                    expenses["supplier"] = ""

    except Exception as e:
        load_error = str(e)

if load_error:
    st.error(f"Could not read this file: {load_error}")

if uploaded is None:
    st.subheader("What the first version can do")
    st.markdown(
        "- Calculate sales, product costs and gross profit.\n"
        "- Highlight products selling below their recorded unit cost.\n"
        "- Summarize uploaded operating expenses.\n"
        "- Flag repeated-looking expense rows for manual review.\n"
        "- Generate an AI explanation when a Groq API key is added."
    )
    st.stop()

if sales.empty and expenses.empty:
    st.warning("No usable Sales or Expenses data was found. Download the sample template and follow its column names.")
    st.stop()

# ---------- Summary ----------
st.header("Business overview")
total_sales = float(sales["sales_amount"].sum()) if not sales.empty else 0.0
total_cost = float(sales["product_cost"].sum()) if not sales.empty else 0.0
gross_profit = float(sales["gross_profit"].sum()) if not sales.empty else 0.0
total_expenses = float(expenses["amount"].sum()) if not expenses.empty else 0.0
net_after_listed_expenses = gross_profit - total_expenses
gross_margin = (gross_profit / total_sales * 100) if total_sales else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Sales", f"{total_sales:,.2f}")
c2.metric("Product costs", f"{total_cost:,.2f}")
c3.metric("Gross profit", f"{gross_profit:,.2f}")
c4.metric("Listed expenses", f"{total_expenses:,.2f}")

if not sales.empty:
    st.metric("Gross margin", f"{gross_margin:.1f}%")
if not sales.empty and not expenses.empty:
    st.metric("Profit after listed expenses", f"{net_after_listed_expenses:,.2f}")
    st.caption("This is an estimate based only on the uploaded sales, product costs and listed expenses. It may exclude taxes, salaries, depreciation or other costs.")

# ---------- Product analysis ----------
if not sales.empty:
    st.header("Product profitability")
    product_summary = sales.groupby("product", as_index=False).agg(
        quantity=("quantity", "sum"),
        sales=("sales_amount", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
    )
    product_summary["gross_margin_pct"] = product_summary.apply(
        lambda r: r["gross_profit"] / r["sales"] * 100 if r["sales"] else 0, axis=1
    )
    st.dataframe(product_summary, use_container_width=True)
    fig = px.bar(product_summary, x="product", y="gross_profit", title="Gross profit by product")
    st.plotly_chart(fig, use_container_width=True)

    loss_products = product_summary[product_summary["gross_profit"] < 0]
    if not loss_products.empty:
        st.warning("Products with negative gross profit were found. Review their recorded selling prices and costs.")
        st.dataframe(loss_products[["product", "gross_profit", "gross_margin_pct"]], use_container_width=True)
    else:
        st.success("No negative gross-profit products were found in the uploaded sales data.")

# ---------- Expense analysis ----------
if not expenses.empty:
    st.header("Expense analysis")
    expense_summary = expenses.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    st.dataframe(expense_summary, use_container_width=True)
    fig = px.bar(expense_summary, x="category", y="amount", title="Expenses by category")
    st.plotly_chart(fig, use_container_width=True)

    duplicate_cols = [c for c in ["date", "category", "description", "amount", "supplier"] if c in expenses.columns]
    if duplicate_cols:
        possible_duplicates = expenses[expenses.duplicated(subset=duplicate_cols, keep=False)]
        if not possible_duplicates.empty:
            st.warning("Possible duplicate expense rows found. Check these records; identical rows are not automatically proof of duplicate payments.")
            st.dataframe(possible_duplicates, use_container_width=True)

# ---------- AI insights ----------
st.header("AI explanation and recommendations")
st.write("Groq is optional. Add your API key in Streamlit Cloud Secrets to enable this section.")

api_key = None
try:
    api_key = st.secrets.get("GROQ_API_KEY", None)
except Exception:
    api_key = os.getenv("GROQ_API_KEY")

if st.button("Generate AI insights", type="primary", disabled=not bool(api_key)):
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        facts = {
            "total_sales": round(total_sales, 2),
            "total_product_cost": round(total_cost, 2),
            "gross_profit": round(gross_profit, 2),
            "listed_expenses": round(total_expenses, 2),
            "profit_after_listed_expenses": round(net_after_listed_expenses, 2) if not sales.empty and not expenses.empty else None,
            "product_summary": product_summary.to_dict(orient="records") if not sales.empty else [],
            "expense_summary": expense_summary.to_dict(orient="records") if not expenses.empty else [],
        }
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a careful small-business financial assistant. Explain only the supplied figures. Do not invent numbers. Describe findings as possible issues to investigate, not proof of fraud. Give practical, concise recommendations. Mention missing information when relevant."},
                {"role": "user", "content": "Review these calculated business results and provide a short summary, possible concerns, and practical recommendations:\n" + str(facts)}
            ],
            temperature=0.2,
        )
        st.markdown(response.choices[0].message.content)
    except Exception as e:
        st.error(f"AI request failed: {e}")
elif not api_key:
    st.info("To enable AI insights, add GROQ_API_KEY in the app's Streamlit Cloud Secrets after deployment.")

st.caption("MarginLeak AI • First MVP • Verify all records before making business decisions.")
