from types import SimpleNamespace
from uuid import uuid4

from app.graph.provenance import delete_document_graph, graph_driver, related_passages, replace_document_graph


def test_local_neo4j_provenance_is_scoped_updated_and_deleted():
    tenant, other_tenant, document = uuid4(), uuid4(), uuid4()
    chunk = SimpleNamespace(id=uuid4(), text="Orion depends on Atlas.", start_offset=0)
    with graph_driver() as driver:
        driver.verify_connectivity()
        try:
            assert replace_document_graph(driver, tenant, document, 1, [chunk]) == 1
            own = related_passages(driver, tenant, "What does Orion depend on?")
            assert len(own) == 1
            assert own[0]["document_id"] == str(document)
            assert own[0]["chunk_id"] == str(chunk.id)
            assert own[0]["quote"] == "Orion depends on Atlas"
            assert related_passages(driver, other_tenant, "Orion") == []
            updated = SimpleNamespace(id=uuid4(), text="Orion uses Apollo.", start_offset=100)
            assert replace_document_graph(driver, tenant, document, 2, [updated]) == 1
            assert related_passages(driver, tenant, "Atlas") == []
            assert related_passages(driver, tenant, "Orion")[0]["version"] == 2
            delete_document_graph(driver, tenant, document)
            assert related_passages(driver, tenant, "Orion") == []
        finally:
            delete_document_graph(driver, tenant, document)
