import os
import sys
import csv
import json
import textwrap
from typing import List, Dict

import requests

API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    sys.stderr.write("Error: GROQ_API_KEY environment variable not set\n")
    sys.exit(1)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

SYSTEM_PROMPT = (
    "You are an expert sales analyst. Summarize a sales call transcript. "
    "Provide a concise bullet list (max 5 items) covering: 1) main prospect need, 2) product/solution discussed, "
    "3) objections raised, 4) next steps agreed, 5) any follow‑up actions. "
    "If any element is missing, state \"None\". Output JSON with keys: need, solution, objections, next_steps, follow_up."
)

def chunk_text(text: str, max_tokens: int = 3000) -> List[str]:
    """Very simple chunker – split on double new‑lines, then join until size limit.
    Groq's model (llama3‑8b‑8192) can handle ~8k tokens, we stay well below.
    """
    chunks = []
    current = []
    current_len = 0
    for para in text.split("\n\n"):
        para_len = len(para.split())
        if current_len + para_len > max_tokens:
            chunks.append("\n\n".join(current))
            current = [para]
            current_len = para_len
        else:
            current.append(para)
            current_len += para_len
    if current:
        chunks.append("\n\n".join(current))
    return chunks

def summarize_transcript(transcript: str) -> Dict[str, str]:
    chunks = chunk_text(transcript)
    # If multiple chunks, summarize each then combine – simple approach.
    summaries = []
    for chunk in chunks:
        payload = {
            "model": "llama3-8b-8192",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": chunk},
            ],
            "temperature": 0.2,
        }
        resp = requests.post(API_URL, headers=HEADERS, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        try:
            summary = json.loads(content)
        except json.JSONDecodeError:
            # Fallback: try to extract JSON-like part
            start = content.find('{')
            end = content.rfind('}')
            summary = json.loads(content[start:end+1]) if start != -1 and end != -1 else {}
        summaries.append(summary)
    # Merge summaries (simple overwrite – later chunks win)
    merged = {}
    for s in summaries:
        merged.update(s)
    return merged

def read_csv(path: str) -> List[Dict[str, str]]:
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = [row for row in reader]
    return rows

def write_json(path: str, data: List[Dict]):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def main(argv: List[str]):
    if len(argv) != 3:
        sys.stderr.write(
            "Usage: python main.py <input.csv> <output.json>\n"
            "CSV must contain at least columns: id, transcript\n"
        )
        sys.exit(1)
    in_path, out_path = argv[1], argv[2]
    rows = read_csv(in_path)
    results = []
    for i, row in enumerate(rows, 1):
        call_id = row.get('id') or f"row-{i}"
        transcript = row.get('transcript', '')
        if not transcript.strip():
            sys.stderr.write(f"[WARN] No transcript for {call_id}, skipping\n")
            continue
        try:
            summary = summarize_transcript(transcript)
            results.append({"id": call_id, "summary": summary})
            sys.stdout.write(f"[OK] Summarized {call_id}\n")
        except Exception as e:
            sys.stderr.write(f"[ERROR] {call_id}: {e}\n")
    write_json(out_path, results)
    sys.stdout.write(f"Finished. {len(results)} summaries written to {out_path}\n")

if __name__ == "__main__":
    main(sys.argv)
