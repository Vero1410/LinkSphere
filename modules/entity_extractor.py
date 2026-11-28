from __future__ import annotations
from collections import defaultdict
import re
import spacy

MODEL_NAME = "en_core_web_sm"
LABELS = {
    "PERSON": "Person",
    "ORG": "Organization",
    "GPE": "Location",
    "LOC": "Location",
    "FAC": "Facility",
    "DATE": "Date",
    "TIME": "Time",
    "EVENT": "Event",
    "PRODUCT": "Product",
    "WORK_OF_ART": "Work of art",
    "NORP": "Group",
    "MONEY": "Money",
    "PERCENT": "Percentage",
    "LAW": "Law",
    "LANGUAGE": "Language",
}

def load_nlp():
    try:
        return spacy.load(MODEL_NAME)
    except OSError as exc:
        raise RuntimeError(
            "The spaCy English model is missing. Run: python -m spacy download en_core_web_sm"
        ) from exc

def normalize_entity(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip(" \t\r\n.,;:()[]{}\"'")
    return cleaned

def extract_entities(documents):
    nlp = load_nlp()
    aggregate = defaultdict(lambda: {
        "entity": "", "label": "", "frequency": 0, "documents": set(), "document_counts": defaultdict(int)
    })
    for source in documents:
        # Keep processing bounded and avoid very large NLP documents in one pass.
        for paragraph in source["paragraphs"]:
            parsed = nlp(paragraph[:100000])
            for ent in parsed.ents:
                canonical = normalize_entity(ent.text)
                if not canonical or len(canonical) < 2:
                    continue
                label = LABELS.get(ent.label_)
                if not label:
                    continue
                key = (canonical.casefold(), label)
                item = aggregate[key]
                item["entity"] = canonical
                item["label"] = label
                item["frequency"] += 1
                item["documents"].add(source["name"])
                item["document_counts"][source["name"]] += 1
    results = []
    for item in aggregate.values():
        results.append({
            "entity": item["entity"],
            "label": item["label"],
            "frequency": item["frequency"],
            "documents": sorted(item["documents"]),
            "document_count": len(item["documents"]),
            "document_counts": dict(item["document_counts"]),
        })
    return sorted(results, key=lambda x: (-x["frequency"], x["entity"].casefold()))
