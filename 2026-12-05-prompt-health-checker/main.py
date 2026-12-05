import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import List, Dict, Tuple

# ---------- Helper Functions ----------

def load_prompts(file_path: str) -> List[str]:
    """Read prompts from a file. Supports .txt (one per line) and .json (list)."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Prompt file not found: {file_path}")
    if p.suffix.lower() == ".json":
        with p.open() as f:
            data = json.load(f)
        if isinstance(data, list):
            return [str(item).strip() for item in data if str(item).strip()]
        raise ValueError("JSON prompt file must contain a list of strings.")
    # default to txt, one prompt per line (ignore empty lines)
    with p.open() as f:
        return [line.strip() for line in f if line.strip()]

def token_estimate(text: str) -> int:
    """Very rough token count: split on whitespace and punctuation."""
    return len(re.findall(r"\w+", text))

def readability_score(text: str) -> float:
    """Calculate a simple Flesch‑Kincaid grade level approximation.
    Uses average sentence length and average syllables per word.
    """
    sentences = re.split(r"[.!?]+", text)
    sentences = [s for s in sentences if s.strip()]
    words = re.findall(r"\w+", text)
    if not sentences or not words:
        return 0.0
    avg_sentence_len = len(words) / len(sentences)
    syllable_count = sum(count_syllables(w) for w in words)
    avg_syllables = syllable_count / len(words)
    # Flesch‑Kincaid Grade Level formula
    return 0.39 * avg_sentence_len + 11.8 * avg_syllables - 15.59

def count_syllables(word: str) -> int:
    word = word.lower()
    vowels = "aeiouy"
    count = 0
    prev_char_vowel = False
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_char_vowel:
            count += 1
        prev_char_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)

def instruction_presence(text: str) -> bool:
    """Detect if the prompt contains a clear instruction verb at the start."""
    instruction_verbs = [
        "write", "generate", "create", "list", "explain", "summarize",
        "translate", "compare", "classify", "extract", "produce",
        "give", "provide", "find", "identify", "suggest", "outline",
    ]
    first_word = text.strip().split()[0].lower() if text.strip() else ""
    return first_word in instruction_verbs

def duplicate_check(prompts: List[str]) -> List[Tuple[int, int]]:
    """Return list of index pairs that are near‑duplicates (≥80% token overlap)."""
    token_sets = [set(re.findall(r"\w+", p.lower())) for p in prompts]
    duplicates = []
    for i in range(len(prompts)):
        for j in range(i + 1, len(prompts)):
            inter = token_sets[i] & token_sets[j]
            union = token_sets[i] | token_sets[j]
            if union and len(inter) / len(union) >= 0.8:
                duplicates.append((i, j))
    return duplicates

def score_prompt(text: str) -> Dict[str, any]:
    """Generate a health report for a single prompt."""
    tokens = token_estimate(text)
    readability = readability_score(text)
    has_instruction = instruction_presence(text)
    # Simple heuristic score (0‑100)
    score = 0
    score += min(tokens, 150) * 0.2  # favor concise prompts
    score += max(0, 12 - readability) * 5  # lower grade level -> higher score
    score += 10 if has_instruction else -10
    score = max(0, min(100, round(score)))
    return {
        "text": text,
        "token_count": tokens,
        "readability_grade": round(readability, 1),
        "has_instruction": has_instruction,
        "score": score,
    }

def aggregate_report(reports: List[Dict[str, any]]) -> str:
    lines = []
    lines.append("# Prompt Health Report\n")
    total = len(reports)
    avg_score = sum(r["score"] for r in reports) / total if total else 0
    lines.append(f"**Total prompts:** {total}")
    lines.append(f"**Average health score:** {avg_score:.1f}\n")
    for idx, r in enumerate(reports, 1):
        lines.append(f"## Prompt {idx}\n")
        lines.append(f"**Score:** {r['score']} / 100")
        lines.append(f"- Tokens: {r['token_count']}")
        lines.append(f"- Readability grade: {r['readability_grade']}")
        lines.append(f"- Starts with instruction: {'✅' if r['has_instruction'] else '❌'}\n")
        lines.append(f"```\n{r['text']}\n```\n")
    return "\n".join(lines)

# ---------- CLI ----------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Prompt Health Checker – a lightweight CLI to evaluate LLM prompts for readability, brevity, and instruction clarity."
    )
    parser.add_argument(
        "prompt_file",
        help="Path to a .txt (one per line) or .json (list) file containing prompts.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="prompt_report.md",
        help="File to write the markdown report to (default: prompt_report.md).",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    try:
        prompts = load_prompts(args.prompt_file)
    except Exception as e:
        sys.exit(f"Error loading prompts: {e}")

    if not prompts:
        sys.exit("No prompts found in the provided file.")

    reports = [score_prompt(p) for p in prompts]
    dup_pairs = duplicate_check(prompts)
    report_md = aggregate_report(reports)
    if dup_pairs:
        dup_section = ["## Detected Near‑Duplicate Prompts\n"]
        for i, j in dup_pairs:
            dup_section.append(f"- Prompt {i+1} ↔ Prompt {j+1}")
        report_md += "\n" + "\n".join(dup_section)

    try:
        Path(args.output).write_text(report_md, encoding="utf-8")
        print(f"Report written to {args.output}")
    except Exception as e:
        sys.exit(f"Failed to write report: {e}")

if __name__ == "__main__":
    main()
