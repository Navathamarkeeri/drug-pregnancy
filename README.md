# 💊 Pharmacy Safety & ADR Risk Assessment Agent

An AI agent that helps users understand drug safety: side effects, pregnancy risk, alcohol interaction, and abuse potential—in plain language, with strict medical guardrails.

https://drug-pregnancy-ybaaxdmasl9cemrpwbuvnz.streamlit.app/


## Problem Statement

- Patients and caregivers often struggle to interpret drug labels and safety information.
- Key risks (pregnancy category, alcohol interaction, abuse potential, severe ADRs) are buried in long text.
- There is a need for a **single, clear risk level** and **plain-language explanation** without replacing a doctor’s advice.

---

## Solution

This app lets anyone **enter a drug name** and get:

- **Risk level** (Low / Moderate / High) with a simple score  
- **Explanation** of why that level was assigned  
- **Risk factors** (pregnancy, CSA schedule, alcohol, ADR severity)  
- **Safety advice** and a **medical disclaimer**

It combines **rule-based logic** (fixed medical rules) with an **optional LLM** (OpenAI) for explanations. The app works **without an API key** (rule-based only); with a key, it adds AI-generated explanations.

---

## Key Features

| Feature | Description |
|--------|-------------|
| **Drug lookup** | Search by brand or generic name against a structured dataset |
| **ADR analysis** | NLP-style scan of side-effect text for severity indicators |
| **Risk engine** | Rules for pregnancy category, CSA schedule, alcohol interaction |
| **LLM explanation** | Optional OpenAI-backed summary in simple language |
| **Safety guardrails** | No diagnosis, no prescription; always disclaimer + “consult a professional” |

---

## Risk Classification (Summary)

- **HIGH** – Pregnancy D/X, CSA 1–2, or strong life-threatening ADR signals  
- **MODERATE** – Pregnancy C, alcohol caution, several moderate ADR signals  
- **LOW** – Pregnancy A/B, no/minimal alcohol concern, mild ADR profile  

---

## How to Run

**From the project root** (folder that contains `app.py`, `ui/`, `data/`):

```bash
pip install -r requirements.txt
python -m streamlit run ui/streamlit_app.py
```

Open **http://localhost:8501**.  
Optional: set `OPENAI_API_KEY` in the environment (or in the app sidebar) for AI explanations.

**Deploy (e.g. Streamlit Cloud):**  
Point the app to this repo and set **Main file path** to `ui/streamlit_app.py`. Add `OPENAI_API_KEY` in secrets so visitors can use the app without entering a key.

---

## Key Points

- **Problem:** Hard to get a clear, concise drug safety summary from long labels.  
- **Solution:** One place to type a drug name and get risk level, explanation, factors, and advice.  
- **Tech:** Python, Streamlit, LangChain/OpenAI (optional), pandas, rule-based risk engine, ADR text analysis.  
- **Safety:** Rule-based classification; LLM used only for explanation. No diagnosis or prescription; disclaimer always shown.  
- **Audience:** Patients, caregivers, students, or anyone who wants a quick, readable safety snapshot—always with “consult a healthcare professional.”

---

## Disclaimer

**This system provides safety information only and does not replace medical advice. Always consult a qualified healthcare professional before making decisions about medications.**
