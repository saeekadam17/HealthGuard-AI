# 🛡️ HealthGuard-AI
### Medical Fake News Detection — College Demonstration Prototype

HealthGuard-AI is a Streamlit application concept for screening medical claims, explaining risk signals, saving analysis history, visualizing activity, and optionally searching the Google Fact Check Tools API.

## Important scope note
This submission is a working educational prototype. Its current classifier is a transparent **rule-based screening demo**, not a trained BERT/RoBERTa model. Its displayed confidence is a rule-match strength indicator, **not** the probability that a claim is true. It does not diagnose or provide medical advice.

The original project guide proposes BERT, RoBERTa, mBERT, PyTorch, LIME, ensemble learning, multilingual evaluation, and a target accuracy. Those require labelled training data, model training, validation, and evaluation. This prototype does not claim those results.

## Features
- Professional multi-page dashboard and navigation
- Medical claim input and risk-language screening
- Explanation of detected language patterns
- Risk indicator and transparent confidence indicator
- Optional Google Fact Check API lookup
- Local analysis history saved in `data/history.json`
- Analytics charts with Plotly
- CSV export of individual results and history
- English, Hindi, Marathi and other language input (the current rule patterns are English-language patterns; non-English text can be entered but is not equivalently classified)

## Run in VS Code (Windows)
1. Install Python 3.10 or newer from https://www.python.org/downloads/
2. Extract the ZIP file.
3. Open the `HealthGuard-AI` folder in VS Code.
4. Open Terminal → New Terminal.
5. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
6. Activate it:
   ```powershell
   .venv\Scripts\activate
   ```
7. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
8. Start the application:
   ```powershell
   streamlit run app.py
   ```
9. The browser should open automatically. If not, visit the Local URL shown in the terminal (usually http://localhost:8501).

## Optional Google Fact Check API
1. Create/enable a Google Fact Check Tools API key in Google Cloud.
2. Copy `.env.example` to `.env`.
3. Add your key after `GOOGLE_FACTCHECK_API_KEY=`.
4. Restart Streamlit.
Do not upload `.env` or share your API key publicly.

## Suggested demo flow
1. Open Overview and explain the purpose.
2. Go to Claim Analyzer.
3. Paste: `This secret remedy is a guaranteed cure for diabetes and has no side effects.`
4. Explain the risk phrases detected and why the tool asks users to verify the claim.
5. Show the history page and analytics page.
6. Explain that the project roadmap proposes transformer models and LIME as future advanced modules.

## Project structure
```text
HealthGuard-AI/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── analyzer.py
│   └── factcheck.py
└── data/
    └── (history is created automatically)
```

## Safety
HealthGuard-AI is not a medical device, diagnosis system, or substitute for professional medical advice. A claim labelled “Needs Verification” is not confirmed true. Always consult qualified healthcare professionals and reputable medical/public-health sources.
