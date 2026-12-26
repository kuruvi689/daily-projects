import argparse, json, os, sys, textwrap
from pathlib import Path

try:
    from sumy.parsers.plaintext import PlaintextParser
    from sumy.nlp.tokenizers import Tokenizer
    from sumy.summarizers.lsa import LsaSummarizer
except ImportError:
    sys.exit('Missing dependencies. Install with: pip install sumy')

def load_email_thread(path: Path) -> str:
    """Load a plain‑text email thread file.
    The file may contain multiple messages separated by a line of dashes
    ("---"). All content is concatenated for summarisation.
    """
    if not path.is_file():
        raise FileNotFoundError(f"{path} does not exist")
    return path.read_text(encoding="utf-8")

def summarize(text: str, sentences: int = 3) -> str:
    """Return a short summary using LSA summariser from *sumy*.
    Parameters
    ----------
    text: str
        Full email thread.
    sentences: int
        Number of sentences in the summary.
    """
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LsaSummarizer()
    summary = summarizer(parser.document, sentences)
    return " ".join(str(s) for s in summary)

def format_output(summary: str, json_out: bool) -> str:
    if json_out:
        return json.dumps({"summary": summary}, ensure_ascii=False, indent=2)
    return textwrap.fill(summary, width=80)

def main() -> None:
    p = argparse.ArgumentParser(
        description="Summarise an email thread (plain text) into a short paragraph."
    )
    p.add_argument("file", type=Path, help="Path to the .txt file containing the email thread")
    p.add_argument("-n", "--sentences", type=int, default=3, help="Number of sentences in the summary")
    p.add_argument("-j", "--json", action="store_true", help="Output result as JSON")
    args = p.parse_args()

    try:
        raw = load_email_thread(args.file)
    except Exception as e:
        sys.exit(str(e))

    summary = summarize(raw, sentences=args.sentences)
    print(format_output(summary, args.json))

if __name__ == "__main__":
    main()
