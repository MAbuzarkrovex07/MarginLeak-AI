# MarginLeak AI

**Find the Leak. Protect Your Profit.**

MarginLeak AI is a Streamlit-based financial review assistant for small businesses. It analyses uploaded sales and expense records, highlights items that may need attention, and provides document question-answering with retrieval-augmented generation (RAG).

## Main features

### Financial analysis
- Upload an Excel workbook or CSV sales/expense file.
- Enter a small set of records manually.
- Calculate sales, product costs, gross profit and gross margin using Pandas.
- Review negative-gross-profit and low-margin products.
- Summarise expenses by category.
- Flag statistically unusual expense amounts and possible identical expense rows for human review.
- Generate AI explanations using Groq. Numerical calculations are performed by Python/Pandas, not by the language model.

### Business Documents Chat (RAG)
- Upload PDF, Word (`.docx`), text (`.txt`), CSV and Excel (`.xlsx`) documents.
- Extract text, split it into overlapping sections and retrieve relevant sections for a question.
- Use the retrieved sections as context for a Groq-generated answer.
- Show the retrieved passages and their document/page or sheet labels so the user can check the source.

**Retrieval note:** This first hosted version uses local TF-IDF character n-gram retrieval through scikit-learn. It is a lightweight retrieval-augmented generation implementation and does not require a separate embedding API or vector database. It is based on text similarity, not deep semantic understanding, so questions using wording close to the source generally retrieve better results. A scanned/image-only PDF may not contain extractable text and may require OCR before upload.

### Reports
- Export the current financial review to Excel.
- Export a PDF summary with product and expense tables.

## Expected Excel format

A workbook can contain these sheets:

### `Sales` sheet
Required columns:
- `product`
- `quantity`
- `unit_selling_price`
- `unit_cost`

Optional columns:
- `date`
- `supplier`

### `Expenses` sheet
Required column:
- `amount`

Optional columns:
- `date`
- `category`
- `description`
- `supplier`

Column names such as `item`, `product_name`, `qty`, `selling_price`, `cost_price` and `expense` are also recognised through basic aliases.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   streamlit run app.py
   ```

## Configure Groq

Create `.streamlit/secrets.toml` locally:

```toml
GROQ_API_KEY = "paste-your-key-here"
```

Never commit `secrets.toml` or publish your API key. The `.gitignore` file excludes it.

For Streamlit Community Cloud, open the app's **Settings → Secrets** and add the same key there.

The app currently uses the Groq model `openai/gpt-oss-20b`. Model availability can change; if Groq reports that the model is unavailable, update the model name to one enabled for your Groq account.

## Deploy to Streamlit Community Cloud

1. Upload the contents of this folder to your GitHub repository.
2. Select the repository's `main` branch in Streamlit Community Cloud.
3. Set the app file path to `app.py`.
4. Deploy the app.
5. Add `GROQ_API_KEY` under the app's Secrets settings.

## Important limitations and safe use

- MarginLeak AI is a decision-support tool, not audited accounting software or tax advice.
- “Profit after listed expenses” subtracts only expenses present in the uploaded file. Missing costs are not included.
- Unusual expenses and possible duplicates are review signals, not proof of fraud or error.
- Check extracted figures against original records, especially when using PDF or Word files.
- RAG answers are based on retrieved document excerpts. Always inspect the cited source passages; the system may miss relevant text or retrieve an imperfect match.
- Uploaded business records can be sensitive. Upload only documents you are authorised to use, and avoid highly sensitive personal or financial information. Retrieved passages are sent to Groq when an AI answer is generated.
- This app does not provide user accounts or persistent private document storage. Treat the hosted app as a prototype unless appropriate authentication, access control, retention and privacy measures are added.
