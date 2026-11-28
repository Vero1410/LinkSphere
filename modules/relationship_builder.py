from __future__ import annotations
from collections import defaultdict
from itertools import combinations
import spacy
from modules.entity_extractor import load_nlp, LABELS, normalize_entity

def build_relationships(documents, entity_data):
    """Build weighted undirected links when two recognized entities share a paragraph."""
    nlp = load_nlp()
    allowed = {(e["entity"].casefold(), e["label"]) for e in entity_data}
    weights = defaultdict(int)
    shared_docs = defaultdict(set)

    for source in documents:
        for paragraph in source["paragraphs"]:
            parsed = nlp(paragraph[:100000])
            found = set()
            for ent in parsed.ents:
                label = LABELS.get(ent.label_)
                name = normalize_entity(ent.text)
                if label and (name.casefold(), label) in allowed:
                    found.add(name)
            # One vote per pair per segment, preventing repeated mentions inflating the same paragraph.
            for a, b in combinations(sorted(found, key=str.casefold), 2):
                key = (a, b)
                weights[key] += 1
                shared_docs[key].add(source["name"])

    return [
        {"source": a, "target": b, "weight": weight, "documents": sorted(shared_docs[(a,b)])}
        for (a,b), weight in sorted(weights.items(), key=lambda x: (-x[1], x[0]))
    ]
