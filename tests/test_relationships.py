from modules.relationship_builder import build_relationships

def test_relationship_builder_returns_pairs():
    docs = [{"name":"a.txt","paragraphs":["Alice works at Acme Corporation."]}]
    entities = [
        {"entity":"Alice","label":"Person"},
        {"entity":"Acme Corporation","label":"Organization"},
    ]
    # Requires the downloaded spaCy model.
    result = build_relationships(docs, entities)
    assert isinstance(result, list)
