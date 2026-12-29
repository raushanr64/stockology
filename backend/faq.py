"""Common sawalon ke pakke jawab, bina API ke."""
import json
import re
from pathlib import Path

FILE = Path(__file__).parent / "data" / "faq.json"


def load():
    return json.loads(FILE.read_text(encoding="utf-8"))


def clean(text):
    return " ".join(re.sub(r"[?.!,।]", " ", text.lower()).split())


def has(word, text):
    # word ke shuru se milao: "khol" -> "kholna", par "band" -> "husband" nahi
    return re.search(r"(?<![a-z])" + re.escape(word), text) is not None


def find(question, language):
    q = clean(question)
    faqs = load()
    for item in faqs:  # suggestion button wala exact sawal
        if q in {clean(t) for t in item["question"].values()}:
            return item["answer"][language]
    if len(q.split()) > 10:  # lamba sawal AI ko do
        return None
    matches = [i for i in faqs if all(any(has(w, q) for w in group) for group in i["keywords"])]
    return matches[0]["answer"][language] if len(matches) == 1 else None
