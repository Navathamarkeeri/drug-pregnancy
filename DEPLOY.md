# Deployment checklist (Streamlit Community Cloud)

Use this when deploying to [Streamlit Community Cloud](https://share.streamlit.io/).

## 1. Repository

- Push this project to **GitHub** (public or private; Cloud supports both with the right permissions).
- Ensure these are in the repo:
  - `ui/streamlit_app.py` (main app)
  - `requirements.txt` (at repo root)
  - `data/drugs_side_effects_drugs_com.csv` (dataset)
  - `agent/`, `tools/`, `api/` (code)

## 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **New app**.
3. **Repository:** `your-username/your-repo-name`
4. **Branch:** `main` (or your default branch).
5. **Main file path:** `ui/streamlit_app.py`  
   ⚠️ Use forward slashes. Cloud runs from repo root, so the path is `ui/streamlit_app.py`.

## 3. Secrets (optional but recommended)

So visitors can use the app without entering an API key:

1. In the app’s Cloud dashboard, open **Settings** → **Secrets**.
2. Add:
   ```
   OPENAI_API_KEY = "sk-your-openai-key"
   ```
3. Save. The app will use this key and hide the API key input.

## 4. After deployment

- Open your app URL (e.g. `https://yourapp.streamlit.app`).
- Test: enter a drug name (e.g. **Ibuprofen**) and click **Analyze Drug Safety**.
- If the app fails, check **Logs** in the Cloud dashboard and fix any missing dependency or path.

## Quick verification (local = same as Cloud)

From project root:

```bash
pip install -r requirements.txt
python -m streamlit run ui/streamlit_app.py
```

If this works locally, the same setup should work on Streamlit Cloud.
