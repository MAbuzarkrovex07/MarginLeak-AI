import io
import os
import json
import re
import pandas as pd
import streamlit as st
import plotly.express as px
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="MarginLeak AI", page_icon="◈", layout="wide")

# -------------------- Brand styling --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
  --ink:#172b2b; --teal:#087f78; --teal-dark:#075b57;
  --mint:#e7f5f0; --amber:#e4a72f; --paper:#fbfaf5;
}
html, body, [class*="css"] {font-family:'Manrope',sans-serif!important;}
.stApp {
  background:linear-gradient(135deg,#fbfaf5 0%,#f0f7f4 55%,#fff8e9 100%)!important;
  color:#172b2b!important;
}
.block-container {max-width:1450px;padding-top:1.35rem;padding-bottom:2rem;}
/* Main page text: force high contrast even if the user's Streamlit theme is dark. */
.stApp, .stApp p, .stApp label, .stApp li, .stApp span,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"] {color:#172b2b;}
.stApp [data-testid="stCaptionContainer"], .stApp small {color:#526b67!important;}
/* Sidebar uses a light jade surface, not navy/black. */
[data-testid="stSidebar"] {
  background:linear-gradient(165deg,#e1f3ed 0%,#d2ebe4 55%,#f5f0df 100%)!important;
  border-right:1px solid #b8d8ce;
}
[data-testid="stSidebar"] * {color:#173b38!important;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#42645e!important;}
[data-testid="stSidebar"] [role="radiogroup"] label {
  background:#f8fcfa;border:1px solid #c8e1d8;border-radius:9px;
  padding:7px 10px;margin:3px 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#fff2d5;}
/* KPI cards */
[data-testid="stMetric"] {
  background:#ffffff!important;border:1px solid #cfe2da;border-radius:15px;
  padding:15px;box-shadow:0 5px 18px rgba(23,59,52,.07);
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {color:#48645e!important;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {color:#08766f!important;font-weight:800!important;}
/* Buttons */
.stButton>button,.stDownloadButton>button {
  background:#087f78!important;color:#ffffff!important;border:0!important;
  border-radius:10px;font-weight:700;min-height:42px;
}
.stButton>button p,.stDownloadButton>button p {color:#ffffff!important;}
.stButton>button:hover,.stDownloadButton>button:hover {background:#075b57!important;color:#ffffff!important;}
/* Form controls and upload area */
.stApp input,.stApp textarea,
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"] > div {
  background:#ffffff!important;color:#172b2b!important;
  border-color:#b9d4cb!important;
}
.stApp input::placeholder,.stApp textarea::placeholder {color:#718781!important;}
.stApp [data-baseweb="select"] span,
.stApp [data-baseweb="select"] input {color:#172b2b!important;}
div[data-testid="stFileUploader"] {
  background:#ffffff!important;border:1px dashed #54a79e;border-radius:14px;padding:12px;
}
div[data-testid="stFileUploader"] * {color:#24443f!important;}
div[data-testid="stDataFrame"],div[data-testid="stTable"] {
  background:#ffffff!important;border:1px solid #cfe2da;border-radius:12px;
}
/* Dataframe hover toolbar: make download, search, hide and fullscreen controls visible. */
.stApp [data-testid="stElementToolbar"],
.stApp [data-testid="stElementToolbar"] > div,
.stApp [data-testid="stElementToolbar"] [role="toolbar"] {
  background:#f7fbf9!important;
  color:#173b38!important;
  border:1px solid #a9cec2!important;
  border-radius:9px!important;
  box-shadow:0 3px 12px rgba(23,59,52,.16)!important;
  opacity:1!important;
}
.stApp [data-testid="stElementToolbar"] button,
.stApp [data-testid="stElementToolbar"] [role="button"],
.stApp [data-testid="stElementToolbar"] [data-testid] {
  color:#173b38!important;
  opacity:1!important;
}
.stApp [data-testid="stElementToolbar"] button:hover,
.stApp [data-testid="stElementToolbar"] [role="button"]:hover {
  background:#dcefe8!important;
  color:#075b57!important;
}
.stApp [data-testid="stElementToolbar"] svg,
.stApp [data-testid="stElementToolbar"] svg * {
  color:#173b38!important;
  fill:currentColor!important;
  stroke:currentColor!important;
  opacity:1!important;
}
/* Toolbar popover/menu surfaces and their labels. */
.stApp [data-testid="stPopover"] [data-baseweb="popover"],
.stApp [data-testid="stPopover"] [role="menu"],
.stApp [role="menu"] {
  background:#ffffff!important;
  color:#173b38!important;
  border:1px solid #cfe2da!important;
}
.stApp [role="menu"] *,
.stApp [role="menuitem"] {
  color:#173b38!important;
  opacity:1!important;
}
.stApp [role="menuitem"]:hover {background:#e8f4f0!important;}
div[data-testid="stAlert"] {border-radius:12px;}
/* Distinctive brand banner and review panels */
.hero {
  padding:25px;border-radius:20px;
  background:linear-gradient(110deg,#d9f0e8,#fff0cf 55%,#e5f4ef);
  border:1px solid #c5ded4;margin-bottom:18px;
}
.kicker {color:#08766f!important;text-transform:uppercase;letter-spacing:1.7px;font-size:11px;font-weight:800;}
.review-panel {
  background:#ffffff!important;border:1px solid #c9ded5;
  border-left:4px solid #087f78;border-radius:12px;
  padding:14px 16px;margin:8px 0;color:#172b2b!important;
  font-size:14px;line-height:1.55;
}
.review-panel p,.review-panel span,.review-panel div,.review-panel b {color:#172b2b!important;}
/* API-key warning: use a distinct light amber panel with dark readable text. */
.readable-warning {
  display:block!important;
  background:#fff1cc!important;
  color:#493300!important;
  border:1px solid #d6a43b!important;
  border-left:5px solid #b77900!important;
  border-radius:10px!important;
  padding:13px 16px!important;
  margin:10px 0!important;
  font-size:14px!important;
  line-height:1.55!important;
  opacity:1!important;
}
.readable-warning, .readable-warning * {
  color:#493300!important;
  opacity:1!important;
  visibility:visible!important;
}

/* High-contrast text selection, including browser-highlighted text. */
::selection { background:#f4c85a!important; color:#142b29!important; }
::-moz-selection { background:#f4c85a!important; color:#142b29!important; }
/* Streamlit file uploader: explicitly override its dark dropzone surface. */
.stApp [data-testid="stFileUploaderDropzone"],
.stApp [data-testid="stFileUploaderDropzone"] > div {
  background:#ffffff!important;
  color:#173b38!important;
  border:1px dashed #68a99c!important;
}
.stApp [data-testid="stFileUploaderDropzone"] *,
.stApp [data-testid="stFileUploaderDropzone"] small {
  color:#24443f!important;
}
.stApp [data-testid="stFileUploaderDropzone"] button {
  background:#e5f4ef!important;
  color:#075b57!important;
  border:1px solid #9bcabd!important;
}
.stApp [data-testid="stFileUploaderDropzone"] button * {color:#075b57!important;}
/* Message bars only: readable contrast for upload, document and API-key notices. */
.stApp [data-testid="stAlert"] {
  background:#e8f4f0!important;
  border:1px solid #a9cec2!important;
  border-left:5px solid #087f78!important;
  border-radius:11px!important;
  color:#173b38!important;
  opacity:1!important;
}
.stApp [data-testid="stAlert"] > div,
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span,
.stApp [data-testid="stAlert"] div {
  background:transparent!important;
  color:#173b38!important;
  opacity:1!important;
  visibility:visible!important;
}
.stApp [data-testid="stAlert"] svg {
  color:#08766f!important;
  fill:#08766f!important;
  stroke:#08766f!important;
}
/* API-key notice: amber message bar with dark text, not navy-on-navy. */
.stApp .readable-warning {
  background:#fff1cc!important;
  color:#493300!important;
  border:1px solid #d6a43b!important;
  border-left:5px solid #b77900!important;
}
.stApp .readable-warning, .stApp .readable-warning * {
  background:transparent!important;
  color:#493300!important;
  opacity:1!important;
  visibility:visible!important;
}
/* Keep expanders readable. */
.stApp [data-testid="stExpander"] {background:#fff!important;border:1px solid #d4e4dd;border-radius:12px;}
.stApp [data-testid="stExpander"] summary, .stApp [data-testid="stExpander"] summary * {color:#172b2b!important;}
</style>
""", unsafe_allow_html=True)


def tr(en, ur):
    return en if st.session_state.get("language", "English") == "English" else ur


def norm(df):
    df = df.copy()
    df.columns = [re.sub(r"[^a-z0-9]+", "_", str(c).strip().lower()).strip("_") for c in df.columns]
    aliases = {
        "item": "product",
        "product_name": "product",
        "selling_price": "unit_selling_price",
        "sale_price": "unit_selling_price",
        "cost_price": "unit_cost",
        "price": "amount",
        "expense": "amount",
        "total": "amount",
        "qty": "quantity",
    }
    return df.rename(columns={c: aliases.get(c, c) for c in df.columns})


def num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df


def template_bytes():
    sales = pd.DataFrame([
        {"date": "2026-12-01", "product": "Product A", "quantity": 10, "unit_selling_price": 650, "unit_cost": 500},
        {"date": "2026-12-02", "product": "Product B", "quantity": 5, "unit_selling_price": 850, "unit_cost": 800},
    ])
    expenses = pd.DataFrame([
        {"date": "2026-12-01", "category": "Rent", "description": "Shop rent", "amount": 15000},
        {"date": "2026-12-02", "category": "Utilities", "description": "Electricity", "amount": 5000},
    ])
    b = io.BytesIO()
    with pd.ExcelWriter(b, engine="openpyxl") as w:
        sales.to_excel(w, index=False, sheet_name="Sales")
        expenses.to_excel(w, index=False, sheet_name="Expenses")
    return b.getvalue()


def read_document(upload):
    """Return extracted tables and explanatory text from PDF/DOCX documents."""
    tables = []
    notes = []
    if upload.name.lower().endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(upload.getvalue())) as pdf:
            for page_no, page in enumerate(pdf.pages, 1):
                txt = page.extract_text() or ""
                if txt.strip():
                    notes.append(f"Page {page_no}: {txt[:5000]}")
                for table in (page.extract_tables() or []):
                    clean = [[("" if v is None else str(v).strip()) for v in row] for row in table]
                    clean = [r for r in clean if any(v for v in r)]
                    if len(clean) >= 2:
                        header = clean[0]
                        if len(set(header)) == len(header) and any(header):
                            try:
                                tables.append(pd.DataFrame(clean[1:], columns=header))
                            except Exception:
                                tables.append(pd.DataFrame(clean))
                        else:
                            tables.append(pd.DataFrame(clean))
    else:
        from docx import Document
        doc = Document(io.BytesIO(upload.getvalue()))
        for para in doc.paragraphs:
            if para.text.strip():
                notes.append(para.text.strip())
        for table in doc.tables:
            rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
            if len(rows) >= 2:
                try:
                    tables.append(pd.DataFrame(rows[1:], columns=rows[0]))
                except Exception:
                    tables.append(pd.DataFrame(rows))
    return tables, "\n".join(notes)


def extract_rag_pages(upload):
    """Extract searchable text while retaining a useful source label."""
    name = upload.name
    lower = name.lower()
    raw_bytes = upload.getvalue()
    pages = []
    if lower.endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
            for page_no, page in enumerate(pdf.pages, 1):
                text = (page.extract_text() or "").strip()
                if text:
                    pages.append((f"{name} — page {page_no}", text))
    elif lower.endswith(".docx"):
        from docx import Document
        doc = Document(io.BytesIO(raw_bytes))
        pieces = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                pieces.append(" | ".join(cell.text.strip() for cell in row.cells))
        if pieces:
            pages.append((f"{name} — document", "\n".join(pieces)))
    elif lower.endswith(".txt"):
        pages.append((f"{name} — text file", raw_bytes.decode("utf-8", errors="replace")))
    elif lower.endswith(".csv"):
        frame = pd.read_csv(io.BytesIO(raw_bytes))
        pages.append((f"{name} — CSV", frame.to_string(index=False)))
    elif lower.endswith(".xlsx"):
        book = pd.ExcelFile(io.BytesIO(raw_bytes))
        for sheet in book.sheet_names:
            frame = pd.read_excel(book, sheet_name=sheet)
            if not frame.empty:
                pages.append((f"{name} — sheet: {sheet}", frame.to_string(index=False)))
    return pages


def chunk_document_pages(pages, chunk_size=1200, overlap=180):
    chunks = []
    for source, content in pages:
        content = re.sub(r"\s+", " ", str(content)).strip()
        start = 0
        while start < len(content):
            end = min(len(content), start + chunk_size)
            part = content[start:end].strip()
            if part:
                chunks.append({"source": source, "text": part})
            if end >= len(content):
                break
            start = max(start + 1, end - overlap)
    return chunks


def build_rag_index(chunks):
    texts = [item["text"] for item in chunks]
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(3, 5), max_features=60000, sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def report_excel_bytes(sales, expenses, summary):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame([summary]).to_excel(writer, index=False, sheet_name="Summary")
        if not sales.empty:
            sales.to_excel(writer, index=False, sheet_name="Product Transactions")
        if not expenses.empty:
            expenses.to_excel(writer, index=False, sheet_name="Expenses")
    output.seek(0)
    return output.getvalue()


def report_pdf_bytes(summary, products, expenses):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    output = io.BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    styles = getSampleStyleSheet()
    story = [Paragraph("MarginLeak AI — Financial Review", styles["Title"]), Spacer(1, 8)]
    rows = [["Metric", "Amount"]] + [
        [str(k), f"{v:,.2f}" if isinstance(v, (int, float)) else str(v)]
        for k, v in summary.items()
    ]
    table = Table(rows, hAlign="LEFT", repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#087f78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd8d2")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f7f4")]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([table, Spacer(1, 14)])
    if not products.empty:
        story.append(Paragraph("Product performance", styles["Heading2"]))
        data = [["Product", "Sales", "Gross profit", "Margin %"]]
        for _, r in products.iterrows():
            data.append([
                str(r.get("product", ""))[:40],
                f"{r.get('sales', 0):,.2f}",
                f"{r.get('gross_profit', 0):,.2f}",
                f"{r.get('gross_margin_pct', 0):.1f}%",
            ])
        t = Table(data, hAlign="LEFT", repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9eee7")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.extend([t, Spacer(1, 12)])
    if not expenses.empty:
        story.append(Paragraph("Expense records", styles["Heading2"]))
        data = [["Date", "Category", "Description", "Amount"]]
        for _, r in expenses.head(100).iterrows():
            data.append([
                str(r.get("date", ""))[:18],
                str(r.get("category", ""))[:22],
                str(r.get("description", ""))[:35],
                f"{r.get('amount', 0):,.2f}",
            ])
        t = Table(data, colWidths=[27 * mm, 35 * mm, 75 * mm, 30 * mm], repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9eee7")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.extend([
            t,
            Spacer(1, 8),
            Paragraph(
                "Note: This report is based only on the records supplied. Review source documents before making financial decisions.",
                styles["Italic"],
            ),
        ])
    doc.build(story)
    output.seek(0)
    return output.getvalue()


def make_sales(df):
    df = norm(df)
    needed = ["product", "quantity", "unit_selling_price", "unit_cost"]
    if not all(c in df.columns for c in needed):
        return pd.DataFrame()
    df = num(df, ["quantity", "unit_selling_price", "unit_cost"])
    df["sales_amount"] = df.quantity * df.unit_selling_price
    df["product_cost"] = df.quantity * df.unit_cost
    df["gross_profit"] = df.sales_amount - df.product_cost
    df["gross_margin_pct"] = df.apply(
        lambda r: r.gross_profit / r.sales_amount * 100 if r.sales_amount else 0, axis=1
    )
    return df


def make_expenses(df):
    df = norm(df)
    if "amount" not in df.columns:
        return pd.DataFrame()
    df = num(df, ["amount"])
    if "category" not in df.columns:
        df["category"] = "Uncategorized"
    for c in ["date", "description", "supplier"]:
        if c not in df.columns:
            df[c] = ""
    return df


def get_excel_financial_facts(upload):
    """Calculate exact financial facts from an uploaded Excel workbook using Pandas."""
    book = pd.ExcelFile(io.BytesIO(upload.getvalue()))
    sheets = {s.lower(): s for s in book.sheet_names}

    sales = pd.DataFrame()
    expenses = pd.DataFrame()

    if "sales" in sheets:
        raw = pd.read_excel(book, sheet_name=sheets["sales"])
        sales = make_sales(raw)

    if "expenses" in sheets:
        raw = pd.read_excel(book, sheet_name=sheets["expenses"])
        expenses = make_expenses(raw)

    facts = {}

    if not sales.empty:
        facts["total_sales"] = round(float(sales["sales_amount"].sum()), 2)
        facts["product_costs"] = round(float(sales["product_cost"].sum()), 2)
        facts["gross_profit"] = round(float(sales["gross_profit"].sum()), 2)
        facts["gross_margin_percent"] = (
            round(facts["gross_profit"] / facts["total_sales"] * 100, 2)
            if facts["total_sales"] else 0.0
        )

        products = sales.groupby("product", as_index=False).agg(
            quantity=("quantity", "sum"),
            sales=("sales_amount", "sum"),
            product_cost=("product_cost", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
        products["gross_margin_pct"] = products.apply(
            lambda r: round(r.gross_profit / r.sales * 100, 2) if r.sales else 0.0, axis=1
        )
        facts["top_products_by_gross_profit"] = (
            products.sort_values("gross_profit", ascending=False).head(10).to_dict("records")
        )
        facts["all_products_count"] = int(len(products))

    if not expenses.empty:
        facts["listed_expenses"] = round(float(expenses["amount"].sum()), 2)
        categories = expenses.groupby("category")["amount"].sum()
        facts["expenses_by_category"] = (
            categories.sort_values(ascending=False).round(2).to_dict()
        )

    if "gross_profit" in facts and "listed_expenses" in facts:
        facts["profit_after_listed_expenses"] = round(
            facts["gross_profit"] - facts["listed_expenses"], 2
        )

    return facts


def style_chart(fig, height=440):
    """Apply consistent high-contrast styling to Plotly charts."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Manrope, Arial, sans-serif", size=13, color="#172b2b"),
        title_font=dict(size=17, color="#172b2b"),
        height=height,
        margin=dict(l=24, r=55, t=35, b=55),
        hoverlabel=dict(bgcolor="#173b38", font_color="#ffffff", font_size=13),
        legend=dict(font=dict(color="#172b2b"), title_font=dict(color="#172b2b")),
    )
    fig.update_xaxes(
        title_font=dict(color="#24443f", size=13),
        tickfont=dict(color="#24443f", size=12),
        gridcolor="#e5eee9",
        zerolinecolor="#78928a",
    )
    fig.update_yaxes(
        title_font=dict(color="#24443f", size=13),
        tickfont=dict(color="#24443f", size=12),
        gridcolor="#e5eee9",
        zerolinecolor="#78928a",
    )
    return fig


if "language" not in st.session_state:
    st.session_state.language = "English"

with st.sidebar:
    st.markdown('<div class="kicker" style="color:#08766f!important">BUSINESS CLARITY PLATFORM</div>', unsafe_allow_html=True)
    st.title("◈ MarginLeak AI")
    st.caption("Find the Leak. Protect Your Profit.")
    st.selectbox("Language / زبان", ["English", "اردو"], key="language")
    st.text_input(
    "Your Groq API Key",
    type="password",
    key="user_groq_api_key",
    help="Enter your own Groq API key to use AI features."
)
    st.caption("Your key is used for this active session only.")
    labels = ["Overview", "Products", "Expenses", "AI Insights", "Business Documents Chat", "Simple Data Entry"]
    ur_labels = ["خلاصہ", "مصنوعات", "اخراجات", "AI تجزیہ", "کاروباری دستاویزات چیٹ", "سادہ ڈیٹا انٹری"]
    shown = labels if st.session_state.language == "English" else ur_labels
    selected = st.radio(tr("Workspace", "ورک اسپیس"), shown)
    page = labels[shown.index(selected)]
    st.divider()
    st.caption(tr("Financial review workspace", "کاروباری مالی جائزہ"))

st.markdown(f"""<div class="hero"><div class="kicker">{tr("FINANCIAL CLARITY FOR GROWING BUSINESSES", "ترقی کرتے کاروبار کے لیے مالی وضاحت")}</div>
<h1 style="margin:8px 0;color:#174e50!important">{tr("Find what is quietly reducing your profit.", "معلوم کریں آپ کے منافع میں کمی کہاں ہو رہی ہے۔")}</h1>
<p style="margin:0;color:#45615c">{tr("Bring your business records together and turn them into useful decisions.", "کاروباری ریکارڈ کو مفید فیصلوں میں تبدیل کریں۔")}</p></div>""", unsafe_allow_html=True)

# RAG workspace is independent from the financial workbook upload flow.
if page == "Business Documents Chat":
    st.subheader(tr("Business Documents Chat", "کاروباری دستاویزات سے گفتگو"))
    st.caption(tr(
        "Upload invoices, receipts, reports or spreadsheets, then ask questions about their contents.",
        "انوائس، رسیدیں، رپورٹس یا اسپریڈشیٹ اپ لوڈ کریں اور ان کے بارے میں سوال پوچھیں۔",
    ))
    rag_files = st.file_uploader(
        tr("Upload business documents", "کاروباری دستاویزات اپ لوڈ کریں"),
        type=["pdf", "docx", "txt", "csv", "xlsx"],
        accept_multiple_files=True,
        key="rag_files",
    )
    if st.button(tr("Process documents", "دستاویزات کا تجزیہ کریں"), type="primary", disabled=not rag_files):
        try:
            all_pages = []
            financial_facts = {}

            for file in rag_files:
                all_pages.extend(extract_rag_pages(file))
                if file.name.lower().endswith(".xlsx"):
                    facts = get_excel_financial_facts(file)
                    if facts:
                        financial_facts[file.name] = facts

            chunks = chunk_document_pages(all_pages)
            if not chunks and not financial_facts:
                st.warning(tr(
                    "No readable text was found. Scanned PDFs may need OCR or manual text extraction.",
                    "قابلِ مطالعہ متن نہیں ملا۔ اسکین شدہ PDF کے لیے OCR یا دستی متن درکار ہو سکتا ہے۔",
                ))
            else:
                vectorizer = None
                matrix = None
                if chunks:
                    vectorizer, matrix = build_rag_index(chunks)
                st.session_state.rag_index = {
                    "chunks": chunks,
                    "vectorizer": vectorizer,
                    "matrix": matrix,
                    "files": [f.name for f in rag_files],
                    "financial_facts": financial_facts,
                }
                st.session_state.rag_history = []
                st.success(tr(
                    f"Processed {len(rag_files)} document(s) into {len(chunks)} searchable sections.",
                    f"{len(rag_files)} دستاویزات کے {len(chunks)} قابلِ تلاش حصے تیار ہو گئے۔",
                ))
        except Exception as e:
            st.error(tr("Could not process documents: ", "دستاویزات پراسیس نہیں ہو سکیں: ") + str(e))

    rag = st.session_state.get("rag_index")
    if rag:
        st.caption(tr("Indexed files: ", "شامل کردہ فائلیں: ") + ", ".join(rag["files"]))
        question = st.text_input(
            tr("Ask a question about your documents", "اپنی دستاویزات کے بارے میں سوال پوچھیں"),
            key="rag_question",
        )
        if st.button(tr("Ask documents", "سوال پوچھیں"), disabled=not question.strip()):
            try:
                financial_keywords = [
                    "profit", "sales", "revenue", "cost", "expense",
                    "margin", "product", "earning", "earned",
                    "منافع", "فروخت", "اخراجات", "لاگت",
                ]
                is_financial_question = any(
                    word in question.lower() for word in financial_keywords
                )
                financial_facts = rag.get("financial_facts", {})
                matches = []
                context = ""

                if is_financial_question and financial_facts:
                    context = "\n\n".join(
                        f"SOURCE: {filename}\nFINANCIAL FACTS (calculated by Python): "
                        f"{json.dumps(facts, default=str)}"
                        for filename, facts in financial_facts.items()
                    )
                elif rag.get("vectorizer") is not None and rag.get("matrix") is not None and rag.get("chunks"):
                    query_vector = rag["vectorizer"].transform([question.strip()])
                    scores = cosine_similarity(query_vector, rag["matrix"]).ravel()
                    best = scores.argsort()[::-1][:4]
                    matches = [rag["chunks"][i] for i in best if scores[i] >= 0.04]
                    if not matches:
                        st.warning(tr(
                            "I could not find a matching passage. Try different wording.",
                            "متعلقہ عبارت نہیں ملی۔ سوال کے الفاظ تبدیل کریں۔",
                        ))
                    else:
                        context = "\n\n".join(
                            f"SOURCE: {m['source']}\nCONTENT: {m['text']}"
                            for m in matches
                        )
                else:
                    st.warning(tr(
                        "I could not find a matching passage. Try different wording.",
                        "متعلقہ عبارت نہیں ملی۔ سوال کے الفاظ تبدیل کریں۔",
                    ))

                if context:
                    api_key = st.session_state.get("user_groq_api_key", "").strip()

                    if not api_key:
                        st.markdown(
                            f'<div class="readable-warning">'
                            f'<strong>{tr("API key required", "API key درکار ہے")}</strong><br>'
                            f'{tr("Enter your own Groq API key in the sidebar to use AI features.", "AI فیچرز استعمال کرنے کے لیے سائیڈبار میں اپنی Groq API key درج کریں۔")}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        from groq import Groq
                        lang = (
                            "simple English"
                            if st.session_state.language == "English"
                            else "simple Urdu"
                        )
                        response = Groq(api_key=api_key).chat.completions.create(
                            model="openai/gpt-oss-20b",
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        f"Answer in {lang}. Use only supplied facts "
                                        "or document excerpts. Financial figures "
                                        "are calculated by Python. Do not invent "
                                        "numbers. Distinguish gross profit from "
                                        "profit after listed expenses. Mention "
                                        "when information is unavailable. "
                                        "Cite exact SOURCE labels."
                                    ),
                                },
                                {
                                    "role": "user",
                                    "content": (
                                        f"QUESTION: {question}\n\n"
                                        f"SOURCE INFORMATION:\n{context}"
                                    ),
                                },
                            ],
                            temperature=0.1,
                        )
                        st.markdown(response.choices[0].message.content)

                if matches:
                    with st.expander(tr("Retrieved document passages", "دستاویز سے حاصل شدہ عبارتیں")):
                        for match in matches:
                            st.markdown(f"**{match['source']}**")
                            st.write(match["text"])
            except Exception as e:
                st.error(tr("Document question failed: ", "دستاویز سے جواب حاصل نہیں ہو سکا: ") + str(e))
    else:
        st.info(tr(
            "Upload and process documents to begin. Your documents are used for this app session; avoid uploading highly sensitive information.",
            "شروع کرنے کے لیے دستاویزات اپ لوڈ اور پراسیس کریں۔ انتہائی حساس معلومات اپ لوڈ نہ کریں۔",
        ))
    st.stop()

# Inputs: file upload and manual-entry route
if "manual_sales" not in st.session_state:
    st.session_state.manual_sales = pd.DataFrame([
        {"product": "", "quantity": 0, "unit_selling_price": 0, "unit_cost": 0}
    ])
if "manual_expenses" not in st.session_state:
    st.session_state.manual_expenses = pd.DataFrame([
        {"category": "", "description": "", "amount": 0}
    ])

if page == "Simple Data Entry":
    st.subheader(tr("Enter figures directly", "اعدادوشمار براہ راست درج کریں"))
    st.caption(tr(
        "Use this page when your records are on paper or you only have a few figures.",
        "جب ریکارڈ کاغذ پر ہو یا چند اعداد ہوں تو یہ صفحہ استعمال کریں۔",
    ))
    st.markdown("**Sales records**")
    st.session_state.manual_sales = st.data_editor(
        st.session_state.manual_sales,
        num_rows="dynamic",
        use_container_width=True,
        key="manual_sales_editor",
    )
    st.markdown("**Expense records**")
    st.session_state.manual_expenses = st.data_editor(
        st.session_state.manual_expenses,
        num_rows="dynamic",
        use_container_width=True,
        key="manual_expenses_editor",
    )
    if st.button(tr("Analyse entered data", "درج کردہ ڈیٹا کا تجزیہ کریں"), type="primary"):
        st.session_state.manual_ready = True
    if st.session_state.get("manual_ready"):
        sales = make_sales(st.session_state.manual_sales)
        expenses = make_expenses(st.session_state.manual_expenses)
        st.session_state.processed_sales = sales
        st.session_state.processed_expenses = expenses
        st.success(tr(
            "Your entries are ready. Open Overview, Products or Expenses from the sidebar.",
            "آپ کا ڈیٹا تیار ہے۔ سائیڈبار سے جائزہ، مصنوعات یا اخراجات کھولیں۔",
        ))
    st.stop()

st.subheader(tr("Upload business records", "کاروباری ریکارڈ اپ لوڈ کریں"))
st.caption(tr(
    "Supported: Excel, CSV, PDF and Word (.docx). PDFs/Word files work best when they contain clear tables.",
    "فائلیں: Excel، CSV، PDF اور Word (.docx)۔ PDF/Word میں واضح ٹیبل ہوں تو بہتر نتیجہ ملتا ہے۔",
))
u1, u2 = st.columns([3, 1])
with u1:
    uploaded = st.file_uploader(
        tr("Choose a business file", "کاروباری فائل منتخب کریں"),
        type=["xlsx", "csv", "pdf", "docx"],
    )
with u2:
    st.download_button(
        tr("Download Excel template", "Excel ٹیمپلیٹ"),
        template_bytes(),
        "MarginLeak_template.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

sales = pd.DataFrame()
expenses = pd.DataFrame()
document_notes = ""

if uploaded:
    try:
        name = uploaded.name.lower()
        if name.endswith(".xlsx"):
            x = pd.ExcelFile(io.BytesIO(uploaded.getvalue()))
            sheets = {s.lower(): s for s in x.sheet_names}
            if "sales" in sheets:
                sales = pd.read_excel(x, sheet_name=sheets["sales"])
            if "expenses" in sheets:
                expenses = pd.read_excel(x, sheet_name=sheets["expenses"])
            if sales.empty and expenses.empty:
                st.warning(tr(
                    "Workbook needs a Sales and/or Expenses sheet. You can also use Simple Data Entry.",
                    "Excel میں Sales یا Expenses شیٹ ہونی چاہیے۔ سادہ ڈیٹا انٹری بھی استعمال کر سکتے ہیں۔",
                ))
        elif name.endswith(".csv"):
            raw = pd.read_csv(io.BytesIO(uploaded.getvalue()))
            if {"product", "quantity", "unit_selling_price", "unit_cost"}.issubset(set(norm(raw).columns)):
                sales = raw
            else:
                expenses = raw
        else:
            tables, document_notes = read_document(uploaded)
            if tables:
                st.info(tr(
                    "Tables found in your document. Select which table contains sales or expenses.",
                    "دستاویز میں ٹیبل ملے ہیں۔ منتخب کریں کون سا ٹیبل فروخت یا اخراجات کا ہے۔",
                ))
                for i, t in enumerate(tables):
                    st.markdown(f"**{tr('Extracted table', 'حاصل کردہ ٹیبل')} {i + 1}**")
                    st.dataframe(t, use_container_width=True, hide_index=True)
                options = ["Not used"] + [f"Table {i + 1}" for i in range(len(tables))]
                sc = st.selectbox(tr("Sales table", "فروخت کا ٹیبل"), options, key="sales_table_choice")
                ec = st.selectbox(tr("Expenses table", "اخراجات کا ٹیبل"), options, key="expense_table_choice")
                if sc != "Not used":
                    sales = tables[int(sc.split()[-1]) - 1]
                if ec != "Not used":
                    expenses = tables[int(ec.split()[-1]) - 1]
            else:
                st.warning(tr(
                    "No structured table was detected. Use Simple Data Entry to enter the figures from the document.",
                    "کوئی واضح ٹیبل نہیں ملا۔ دستاویز سے اعداد سادہ ڈیٹا انٹری میں درج کریں۔",
                ))
            if document_notes:
                with st.expander(tr("View extracted document text", "دستاویز سے حاصل شدہ متن دیکھیں")):
                    st.text(document_notes[:12000])
    except Exception as e:
        st.error(tr("Could not read this file: ", "فائل نہیں پڑھی جا سکی: ") + str(e))
        st.stop()
elif "processed_sales" in st.session_state:
    sales = st.session_state.processed_sales
    expenses = st.session_state.processed_expenses
else:
    st.info(tr(
        "Upload a file above or choose Simple Data Entry from the sidebar.",
        "اوپر فائل اپ لوڈ کریں یا سائیڈبار سے سادہ ڈیٹا انٹری منتخب کریں۔",
    ))
    st.stop()

if uploaded:
    sales = make_sales(sales) if not sales.empty else pd.DataFrame()
    expenses = make_expenses(expenses) if not expenses.empty else pd.DataFrame()
if sales.empty and expenses.empty:
    st.warning(tr(
        "No usable sales or expense table was detected. Check column names or enter data manually.",
        "قابل استعمال ڈیٹا نہیں ملا۔ کالم کے نام دیکھیں یا دستی طور پر درج کریں۔",
    ))
    st.stop()

sales_total = float(sales.sales_amount.sum()) if not sales.empty else 0.0
cost_total = float(sales.product_cost.sum()) if not sales.empty else 0.0
gross = float(sales.gross_profit.sum()) if not sales.empty else 0.0
expense_total = float(expenses.amount.sum()) if not expenses.empty else 0.0
net = gross - expense_total
margin = gross / sales_total * 100 if sales_total else 0.0
products = (
    sales.groupby("product", as_index=False).agg(
        quantity=("quantity", "sum"),
        sales=("sales_amount", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
    )
    if not sales.empty
    else pd.DataFrame()
)
if not products.empty:
    products["gross_margin_pct"] = products.apply(
        lambda r: r.gross_profit / r.sales * 100 if r.sales else 0, axis=1
    )
expense_summary = (
    expenses.groupby("category", as_index=False).amount.sum().sort_values("amount", ascending=False)
    if not expenses.empty
    else pd.DataFrame()
)
expense_ratio = expense_total / sales_total * 100 if sales_total else None
outliers = pd.DataFrame()
if not expenses.empty and len(expenses) >= 4:
    q1 = expenses.amount.quantile(0.25)
    q3 = expenses.amount.quantile(0.75)
    iqr = q3 - q1
    if iqr > 0:
        outliers = expenses[expenses.amount > q3 + 1.5 * iqr]

if page == "Overview":
    st.markdown(f'<div class="kicker">{tr("EXECUTIVE SNAPSHOT", "کاروباری خلاصہ")}</div>', unsafe_allow_html=True)
    st.subheader(tr("Your business at a glance", "آپ کے کاروبار کی صورتحال"))
    m = st.columns(4)
    for col, label, value in zip(
        m,
        [tr("Total sales", "کل فروخت"), tr("Product costs", "مصنوعات کی لاگت"), tr("Gross profit", "مجموعی منافع"), tr("Listed expenses", "درج شدہ اخراجات")],
        [sales_total, cost_total, gross, expense_total],
    ):
        col.metric(label, f"{value:,.2f}")
    if not sales.empty and not expenses.empty:
        st.metric(tr("Profit after listed expenses", "درج شدہ اخراجات کے بعد منافع"), f"{net:,.2f}")
        st.caption(tr("Only expenses included in this file are counted; missing costs are excluded.", "صرف فائل میں درج اخراجات شامل ہیں۔"))

    left, right = st.columns([1.45, 1])
    with left:
        st.subheader(tr("Top product performance", "بہترین مصنوعات کی کارکردگی"))
        if not products.empty:
            top_products = products.sort_values("gross_profit", ascending=False).head(10).copy()
            top_products["profit_label"] = top_products["gross_profit"].map(lambda v: f"{v:,.2f}")
            top_products["profit_status"] = top_products["gross_profit"].map(lambda v: "Loss" if v < 0 else "Profit")
            fig = px.bar(
                top_products.sort_values("gross_profit"),
                x="product",
                y="gross_profit",
                color="profit_status",
                color_discrete_map={"Profit": "#087f78", "Loss": "#cf594f"},
                text="profit_label",
                labels={
                    "product": tr("Product", "مصنوعات"),
                    "gross_profit": tr("Gross profit", "مجموعی منافع"),
                    "profit_status": tr("Result", "نتیجہ"),
                },
            )
            fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color="#172b2b", size=12))
            fig.update_layout(showlegend=False, xaxis_tickangle=-25)
            fig = style_chart(fig, height=440)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(tr(
                "Showing up to 10 products ranked by gross profit. Open Products for the full list.",
                "مجموعی منافع کے لحاظ سے زیادہ سے زیادہ 10 مصنوعات دکھائی گئی ہیں۔ مکمل فہرست کے لیے Products کھولیں۔",
            ))
        else:
            st.info(tr("No sales product table found.", "مصنوعات کی فروخت کا ڈیٹا نہیں۔"))
    with right:
        st.subheader(tr("Items to review", "جائزے کے لیے نکات"))
        if not products.empty and (products.gross_profit < 0).any():
            for _, r in products[products.gross_profit < 0].iterrows():
                st.markdown(
                    f'<div class="review-panel">⚠️ {tr("Negative gross profit", "منفی مجموعی منافع")}: <b>{r["product"]}</b> — {r["gross_profit"]:,.2f}</div>',
                    unsafe_allow_html=True,
                )
        elif not products.empty:
            st.markdown(
                f'<div class="review-panel">✓ {tr("No negative gross-profit products found.", "کسی پروڈکٹ کا مجموعی منافع منفی نہیں ملا۔")}</div>',
                unsafe_allow_html=True,
            )
        if not expense_summary.empty:
            top = expense_summary.iloc[0]
            st.markdown(
                f'<div class="review-panel">↗ {tr("Largest expense category", "سب سے زیادہ اخراجات")}: <b>{top.category}</b> — {top.amount:,.2f}</div>',
                unsafe_allow_html=True,
            )
        if expense_ratio is not None:
            st.markdown(
                f'<div class="review-panel">◉ {tr("Expenses are", "اخراجات فروخت کا")} <b>{expense_ratio:.1f}%</b> {tr("of sales.", "ہیں۔")}</div>',
                unsafe_allow_html=True,
            )
        st.caption(tr("Flags are review signals, not proof of wrongdoing.", "یہ جائزے کے اشارے ہیں، غلط کام کا ثبوت نہیں۔"))

    st.subheader(tr("Export financial review", "مالی رپورٹ ڈاؤن لوڈ کریں"))
    report_summary = {
        "Total sales": sales_total,
        "Product costs": cost_total,
        "Gross profit": gross,
        "Gross margin (%)": margin,
        "Listed expenses": expense_total,
        "Profit after listed expenses": net if not sales.empty and not expenses.empty else "Not available",
    }
    ex1, ex2 = st.columns(2)
    with ex1:
        st.download_button(
            tr("Download Excel report", "Excel رپورٹ ڈاؤن لوڈ کریں"),
            report_excel_bytes(sales, expenses, report_summary),
            "MarginLeak_Financial_Report.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with ex2:
        st.download_button(
            tr("Download PDF report", "PDF رپورٹ ڈاؤن لوڈ کریں"),
            report_pdf_bytes(report_summary, products, expenses),
            "MarginLeak_Financial_Report.pdf",
            "application/pdf",
            use_container_width=True,
        )

elif page == "Products":
    st.subheader(tr("Product profitability", "مصنوعات کا منافع"))
    if products.empty:
        st.info(tr("No product data available.", "مصنوعات کا ڈیٹا موجود نہیں۔"))
    else:
        limit = st.slider(
            tr("Review products below this margin (%)", "اس حد سے کم مارجن والی مصنوعات دکھائیں (%)"),
            0,
            50,
            10,
        )
        low = products[(products.gross_margin_pct >= 0) & (products.gross_margin_pct < limit)]
        if not low.empty:
            low_names = ", ".join(low["product"].astype(str))
            st.markdown(
                f"""
                <div style="
                    background-color:#fff4d6;
                    color:#493500;
                    border:1px solid #e5bd61;
                    border-left:5px solid #d69a2d;
                    border-radius:10px;
                    padding:14px 18px;
                    margin:12px 0;
                    font-size:15px;
                    font-weight:600;
                ">
                    ⚠️ {tr("Low-margin products: ", "کم منافع والی مصنوعات: ")}
                    {low_names}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.dataframe(products, use_container_width=True, hide_index=True)

        st.subheader(tr("Gross profit by product", "ہر پروڈکٹ کا مجموعی منافع"))
        chart_data = products.sort_values("gross_profit").copy()
        chart_data["profit_label"] = chart_data["gross_profit"].map(lambda v: f"{v:,.2f}")
        chart_data["profit_status"] = chart_data["gross_profit"].map(lambda v: "Loss" if v < 0 else "Profit")

        fig = px.bar(
            chart_data,
            x="gross_profit",
            y="product",
            orientation="h",
            color="profit_status",
            color_discrete_map={"Profit": "#087f78", "Loss": "#cf594f"},
            text="profit_label",
            labels={
                "gross_profit": tr("Gross profit", "مجموعی منافع"),
                "product": tr("Product", "مصنوعات"),
                "profit_status": tr("Result", "نتیجہ"),
            },
        )
        fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color="#172b2b", size=12))
        fig.update_layout(showlegend=False)
        chart_height = min(1200, max(480, 34 * len(chart_data) + 100))
        fig = style_chart(fig, height=chart_height)
        st.plotly_chart(fig, use_container_width=True)

elif page == "Expenses":
    st.subheader(tr("Expense intelligence", "اخراجات کا تجزیہ"))
    if expenses.empty:
        st.info(tr("No expense records found.", "اخراجات کا ڈیٹا نہیں ملا۔"))
    else:
        st.metric(tr("Total listed expenses", "کل درج شدہ اخراجات"), f"{expense_total:,.2f}")
        st.metric(
            tr("Expenses as % of sales", "فروخت کے مقابلے اخراجات"),
            f"{expense_ratio:.1f}%" if expense_ratio is not None else "—",
        )
        st.subheader(tr("Spending by category", "قسم کے لحاظ سے اخراجات"))
        expense_chart = expense_summary.sort_values("amount", ascending=False).copy()
        expense_chart["amount_label"] = expense_chart["amount"].map(lambda v: f"{v:,.2f}")
        fig = px.bar(
            expense_chart,
            x="category",
            y="amount",
            text="amount_label",
            color_discrete_sequence=["#d69a2d"],
            labels={
                "amount": tr("Expense amount", "اخراجات کی رقم"),
                "category": tr("Expense category", "اخراجات کی قسم"),
            },
        )
        fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color="#172b2b", size=12))
        fig.update_layout(showlegend=False, xaxis_tickangle=-25)
        fig = style_chart(fig, height=440)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(tr(
            "Each expense category has its own column; exact amounts are printed above the columns.",
            "ہر اخراجاتی قسم کا الگ کالم ہے اور مکمل رقم کالم کے اوپر درج ہے۔",
        ))
        st.subheader(tr("Unusually large expense entries", "غیر معمولی بڑی انٹریز"))
        if len(expenses) < 4:
            st.caption(tr("At least 4 rows are needed for this statistical check.", "اس جانچ کے لیے کم از کم 4 انٹریز ضروری ہیں۔"))
        elif outliers.empty:
            st.success(tr("No unusually large entries were flagged.", "کوئی غیر معمولی بڑی انٹری نہیں ملی۔"))
        else:
            st.dataframe(outliers, use_container_width=True, hide_index=True)

        dupcols = [c for c in ["date", "category", "description", "amount", "supplier"] if c in expenses.columns]
        dup = expenses[expenses.duplicated(subset=dupcols, keep=False)] if dupcols else pd.DataFrame()
        st.subheader(tr("Possible duplicate entries", "ممکنہ ڈپلیکیٹ انٹریز"))
        if dup.empty:
            st.success(tr("No identical expense rows found.", "ایک جیسی اخراجات کی انٹریز نہیں ملیں۔"))
        else:
            st.dataframe(dup, use_container_width=True, hide_index=True)
        st.dataframe(expenses, use_container_width=True, hide_index=True)

elif page == "AI Insights":
    st.subheader(tr("AI business analyst", "AI کاروباری تجزیہ کار"))

    key = st.session_state.get("user_groq_api_key", "").strip()

    if not key:
        st.warning(tr(
            "Enter your own Groq API key in the sidebar to use AI Insights.",
            "AI Insights استعمال کرنے کے لیے سائیڈبار میں اپنی Groq API key درج کریں۔"
        ))

    elif st.button(
        tr("Generate AI business review", "AI کاروباری جائزہ تیار کریں"),
        type="primary"
    ):
        try:
            from groq import Groq

            facts = {
                "sales": sales_total,
                "product_costs": cost_total,
                "gross_profit": gross,
                "gross_margin_percent": round(margin, 2),
                "listed_expenses": expense_total,
                "expense_to_sales_percent": round(expense_ratio, 2) if expense_ratio is not None else None,
                "profit_after_listed_expenses": net if not sales.empty and not expenses.empty else None,
                "products": products.to_dict("records") if not products.empty else [],
                "expenses_by_category": expense_summary.to_dict("records") if not expense_summary.empty else [],
                "unusually_large_expenses": outliers.to_dict("records") if not outliers.empty else [],
            }

            lang = (
                "clear, simple English"
                if st.session_state.language == "English"
                else "clear, simple Urdu"
            )

            with st.spinner(tr(
                "Reviewing your figures...",
                "اعدادوشمار کا جائزہ لیا جا رہا ہے..."
            )):
                res = Groq(api_key=key).chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                f"You are a careful small-business financial analyst. Reply in {lang}. "
                                "Use only supplied figures; do not invent numbers. Explain issues as "
                                "review signals, not proof of fraud. Mention missing data."
                            ),
                        },
                        {
                            "role": "user",
                            "content": "Review these business results:\n" + json.dumps(facts, default=str),
                        },
                    ],
                    temperature=0.2,
                )

            st.markdown(res.choices[0].message.content)

        except Exception as e:
            st.error(tr(
                "AI request failed: ",
                "AI درخواست ناکام ہوئی: "
            ) + str(e))

st.divider()
st.caption("MarginLeak AI • Financial analysis and document Q&A • Verify source records before decisions.")
