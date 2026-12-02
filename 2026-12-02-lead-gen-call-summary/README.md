# lead-gen-call-summary

A tiny, SaaS‑ready Python CLI that turns raw sales‑call transcripts into structured, bite‑size summaries.

## 🚀 What it does
- **Input**: CSV with `id` and `transcript` columns (any length).
- **Processing**: Calls the free‑tier **Groq** LLM (`llama3‑8b‑8192`) to extract:
  1. Prospect need
  2. Discussed solution
  3. Objections
  4. Agreed next steps
  5. Follow‑up actions
- **Output**: JSON array of objects `{ "id": ..., "summary": { … } }` ready for downstream dashboards or automation.

## 📦 Install & Run
```bash
# clone repo
git clone https://github.com/yourname/lead-gen-call-summary.git
cd lead-gen-call-summary

# install dependencies (only `requests`)
pip install -r requirements.txt

# set your free Groq key (sign‑up at https://groq.com)
export GROQ_API_KEY=your_key_here   # Windows: set GROQ_API_KEY=your_key_here

# run the CLI
python main.py calls.csv summaries.json
```

## 🛠️ Design principles
- **Modular**: Core logic (`summarize_transcript`, `chunk_text`) lives in pure functions – easy to import in larger services.
- **CPU‑only**: No heavy libraries, runs on any Windows box.
- **Free APIs**: Uses Groq’s free tier; no paid SDKs.
- **SaaS‑ready**: Wrap the CLI in a tiny FastAPI wrapper or schedule it with n8n for a $5‑20 /mo micro‑service.

## 📚 How it works
1. **Chunking** – Breaks massive transcripts into ≤3000‑token pieces to stay inside model limits.
2. **Prompt engineering** – A deterministic system prompt forces the model to output strict JSON.
3. **Merge** – When multiple chunks exist, later chunks overwrite earlier keys – simple but effective for most calls.
4. **Error handling** – Skips empty rows, logs warnings, and continues processing.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## 📈 Next steps for a product
- Add authentication & per‑user quota.
- Persist summaries in Firestore / DynamoDB.
- Expose a REST endpoint via FastAPI.
- Provide a UI (React + Vercel) to upload CSV and view results.
