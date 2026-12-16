from types import SimpleNamespace
from uuid import uuid4

import numpy as np

from app.services.vector_index import DIMENSIONS, index_chunks


def test_identical_chunks_share_embedding_but_keep_distinct_points():
    class Client:
        def collection_exists(self, name):
            return True

        def upsert(self, **kwargs):
            self.points = kwargs["points"]

    class Embedder:
        def embed(self, texts):
            self.texts = texts
            return [np.ones(DIMENSIONS) for _ in texts]

    client, embedder = Client(), Embedder()
    chunks = [SimpleNamespace(id=uuid4(), text=text) for text in ("same", "different", "same")]
    job = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), document_id=uuid4(), version=1)

    index_chunks(client, embedder, chunks, job)

    assert embedder.texts == ["same", "different"]
    assert [point.id for point in client.points] == [str(chunk.id) for chunk in chunks]
    assert len(client.points) == 3
