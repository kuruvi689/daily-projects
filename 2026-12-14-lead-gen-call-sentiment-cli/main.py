import argparse
import json
import os
import re
from collections import Counter

# Simple sentiment word lists (positive/negative). Extend as needed.
POSITIVE_WORDS = {
    "good", "great", "excellent", "positive", "happy", "satisfied",
    "love", "awesome", "fantastic", "pleased", "thanks", "thank",
    "nice", "well", "acceptable", "agree",
}
NEGATIVE_WORDS = {
    "bad", "poor", "negative", "unhappy", "unsatisfied", "hate",
    "terrible", "awful", "disappointed", "problem", "issue", "complaint",
    "reject", "no", "not", "cannot", "cannot", "cannot",
}

def load_transcript(path: str) -> str:
    """Read a plain‑text call transcript.
    Supports .txt and .json (expects {'transcript': '...'}).
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Transcript file not found: {path}")
    _, ext = os.path.splitext(path)
    with open(path, "r", encoding="utf-8") as f:
        if ext.lower() == ".json":
            data = json.load(f)
            return data.get("transcript", "")
        return f.read()

def tokenize(text: str):
    # Very simple word tokeniser – split on non‑letters.
    return re.findall(r"[a-zA-Z]+", text.lower())

def sentiment_score(tokens):
    pos = sum(1 for t in tokens if t in POSITIVE_WORDS)
    neg = sum(1 for t in tokens if t in NEGATIVE_WORDS)
    total = len(tokens) or 1
    # Normalised score between -1 (all negative) and +1 (all positive)
    score = (pos - neg) / total
    return round(score, 3), pos, neg, total

def extract_key_phrases(tokens, n=2, top=5):
    # Very naive n‑gram frequency extractor.
    ngrams = [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]
    most_common = Counter(ngrams).most_common(top)
    return [phrase for phrase, _ in most_common]

def analyse(transcript: str):
    tokens = tokenize(transcript)
    score, pos, neg, total = sentiment_score(tokens)
    key_phrases = extract_key_phrases(tokens, n=2, top=5)
    return {
        "sentiment_score": score,
        "positive_word_count": pos,
        "negative_word_count": neg,
        "total_words": total,
        "overall_sentiment": "positive" if score > 0.05 else "negative" if score < -0.05 else "neutral",
        "top_key_phrases": key_phrases,
    }

def main():
    parser = argparse.ArgumentParser(
        description="Lead‑Gen Call Sentiment CLI – lightweight sentiment analysis for call transcripts"
    )
    parser.add_argument("transcript", help="Path to .txt or .json transcript file")
    parser.add_argument(
        "-o",
        "--output",
        help="Write JSON result to file (default: stdout)",
        default=None,
    )
    args = parser.parse_args()

    try:
        text = load_transcript(args.transcript)
    except Exception as e:
        parser.error(str(e))

    result = analyse(text)
    output = json.dumps(result, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Result written to {args.output}")
    else:
        print(output)

if __name__ == "__main__":
    main()
