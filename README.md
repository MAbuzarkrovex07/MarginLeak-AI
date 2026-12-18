# MarginLeak AI

**Find the Leak. Protect Your Profit.**

A beginner-friendly Streamlit MVP for reviewing small-business sales, product costs and expenses.

## Features
- Upload an Excel workbook with `Sales` and `Expenses` sheets, or upload a sales CSV.
- Download a sample Excel template from the app.
- Calculate sales, product costs, gross profit and gross margin.
- Identify products with negative gross profit.
- Summarize expenses by category.
- Flag identical-looking expense rows for manual review.
- Optional Groq AI explanations.

## Expected Excel format

### Sales sheet
Required columns:
- `date` (optional)
- `product`
- `quantity`
- `unit_selling_price`
- `unit_cost`

### Expenses sheet
Required column:
- `amount`

Optional columns:
- `date`
- `category`
- `description`
- `supplier`

The app also provides a downloadable sample template.

## Run locally (optional)
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`

## Enable Groq AI
Create `.streamlit/secrets.toml` locally:
```toml
GROQ_API_KEY = "paste-your-key-here"
```
Do not upload this file or publish your API key on GitHub.

On Streamlit Community Cloud, open your app's **Settings → Secrets** and add:
```toml
GROQ_API_KEY = "paste-your-key-here"
```

## Deploy
1. Upload the project files to a GitHub repository.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account and select this repository.
4. Set the main file path to `app.py`.
5. Deploy.
6. Add your Groq API key under app Secrets if you want AI insights.

## Important limitations
- This is an MVP, not audited accounting software.
- Profit after listed expenses is only an estimate based on uploaded data.
- Identical expense rows are only possible duplicates and require human review.
- Data quality affects all results.
