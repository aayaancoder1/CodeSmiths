from app.graph.provenance import extract_supported_relations


def test_extracts_only_explicit_source_relationships_with_offsets():
    text = "Orion depends on Atlas. A vague description mentions Apollo. The Service owns Atlas. `API Gateway` calls `Billing Service`."
    relations = extract_supported_relations(text)
    assert [(r.source, r.predicate, r.target) for r in relations] == [
        ("Orion", "DEPENDS_ON", "Atlas"),
        ("API Gateway", "CALLS", "Billing Service"),
    ]
    assert all(text[r.start_offset:r.end_offset] == r.quote for r in relations)
