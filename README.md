# 💊 AI Pharmacy Safety & ADR Risk Assessment Agent

An AI agent that evaluates drug safety, side effects, pregnancy risk, alcohol interaction, and abuse risk, and explains them in simple language with medical guardrails.

## 🏗️ System Architecture

### Core Components

- **User Interface** – asks for drug name
- **Data Lookup Tool** – searches your dataset
- **ADR NLP Analyzer** – analyzes side-effects text
- **Rule-Based Risk Engine** – pregnancy, alcohol, CSA
- **LLM Reasoning Agent** – explains risk clearly
- **Safety Guardrails** – no diagnosis, no prescription

## 📁 Project Structure

```
ai-pharmacy-safety-agent/
│
├── app.py                     # Entry point
├── requirements.txt
├── README.md
│
├── data/
│   └── drugs_side_effects_drugs_com.csv
│
├── tools/
│   ├── drug_lookup.py          # Dataset search
│   ├── adr_analyzer.py         # NLP on side effects
│   └── risk_rules.py           # Safety logic
│
├── agent/
│   └── pharmacy_agent.py       # LangChain agent
│
├── api/
│   └── endpoints.py            # FastAPI endpoints
│
└── ui/
    └── streamlit_app.py        # Simple UI
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Test the Setup (Optional)

Verify the basic components work without OpenAI API:

```bash
python test_setup.py
```

### 3. Set OpenAI API Key

```bash
export OPENAI_API_KEY='your-api-key-here'
```

Or create a `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

**Note:** The agent requires OpenAI API key for LLM explanations, but the core risk classification works without it (using rule-based logic).

### 4. Run the Agent

#### Command Line Interface (CLI)
```bash
python app.py cli --drug "Isotretinoin"
```

#### FastAPI Server
```bash
python app.py api --host 0.0.0.0 --port 8000
```
Then visit: http://localhost:8000/docs

#### Streamlit UI
```bash
python app.py ui
```
Or directly:
```bash
streamlit run ui/streamlit_app.py
```

## 📊 Dataset Columns Used

| Column | Used for |
|--------|----------|
| `drug_name`, `generic_name` | Drug identification |
| `side_effects` | ADR detection + severity |
| `pregnancy_category` | Fetal risk rules |
| `alcohol` | Interaction warning |
| `csa` | Abuse potential |
| `rx_otc` | Prescription safety |
| `drug_classes` | Class-based reasoning |
| `rating` | Confidence signal |

## ⚠️ Risk Classification Logic

### HIGH RISK 🔴
- Pregnancy category D / X
- Side effects mention: breathing difficulty, anaphylaxis
- CSA Schedule 1 / 2

### MODERATE 🟠
- Pregnancy category C
- Severe rash, persistent vomiting
- Alcohol interaction = X

### LOW 🟢
- Pregnancy category A / B
- Mild GI symptoms only

## 🧠 What Makes This an "AI Agent"

Your agent:
- ✅ Chooses which tools to call
- ✅ Reasons over multiple signals
- ✅ Explains why risk is high/medium/low
- ✅ Applies medical safety constraints

That's agent behavior.

## 📝 Example Output

**Drug:** Isotretinoin  
**Risk Level:** 🔴 High  
**Reason:** This drug has a high pregnancy risk (Category X) and may cause severe side effects. Alcohol interaction may increase liver toxicity.  
**Advice:** Do not use during pregnancy. Consult a qualified healthcare professional immediately.  
**Disclaimer:** This system provides safety information only and does not replace medical advice.

## 🔧 API Usage

### POST /assess
```bash
curl -X POST "http://localhost:8000/assess" \
  -H "Content-Type: application/json" \
  -d '{"drug_name": "Isotretinoin"}'
```

### GET /assess/{drug_name}
```bash
curl "http://localhost:8000/assess/Isotretinoin"
```

## 🛡️ Safety Guardrails

- ❌ **NEVER** diagnoses diseases
- ❌ **NEVER** prescribes medications
- ✅ **ALWAYS** includes medical disclaimers
- ✅ **ALWAYS** recommends consulting healthcare professionals
- ✅ Uses rule-based logic for risk classification

## 📦 Dependencies

- `langchain` - Agent orchestration
- `langchain-openai` - OpenAI integration
- `pandas` - Data processing
- `fastapi` - API framework
- `streamlit` - UI framework
- `pydantic` - Data validation

## 🧪 Development

### Phase 1 (Must do) ✅
- [x] Drug lookup from CSV
- [x] Risk rules (pregnancy, alcohol, CSA)
- [x] LLM explanation

### Phase 2 (Enhancement)
- [x] NLP severity extraction from side_effects
- [x] Better explanations
- [ ] Additional safety checks
- [ ] Drug interaction analysis

## 📄 License

This project is for educational purposes. Always consult healthcare professionals for medical advice.

## ⚠️ Disclaimer

**This system provides safety information only and does not replace medical advice. Always consult a qualified healthcare professional before making decisions about medications.**
