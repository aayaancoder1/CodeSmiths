"""
GraphRAG API endpoint — POST /api/ask

Wires the existing verified GraphRAG pipeline (Qdrant → Neo4j → Gemini → Citations)
into FastAPI. Uses the exact same initialization pattern as test_citations.py.
"""
import os
import logging
from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import Identity, get_current_identity
from app.db.session import get_db_session
from app.services.grounded_answer import ModelUnavailable, answer_question

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["GraphRAG"])


# --- Request / Response Schemas ---

class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="The user's question")
    tenant_id: str = Field(default="tenant-123", description="Tenant isolation ID")


class SourceItem(BaseModel):
    index: int
    document_id: str


class EntityItem(BaseModel):
    label: str
    node_id: str
    properties: dict = {}


class RelationshipItem(BaseModel):
    source_id: str
    target_id: str
    type: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem] = []
    entities: list[EntityItem] = []
    relationships: list[RelationshipItem] = []


# --- Lazy-initialized singletons ---
# Heavy ML models and DB connections are initialized once on first request,
# not at import time, so the server starts fast.

_initialized = False
_embedding_service = None
_qdrant_client = None
_neo4j_adapter = None
_rag_service = None
_citation_service = None


def _ensure_initialized():
    """Initialize all subsystem connections on first call. Thread-safe via GIL for demo."""
    global _initialized, _embedding_service, _qdrant_client, _neo4j_adapter, _rag_service, _citation_service

    if _initialized:
        return

    logger.info("Initializing GraphRAG pipeline subsystems...")

    # 1. Embeddings
    from backend.embeddings.provider import SentenceTransformerProvider
    from backend.embeddings.service import EmbeddingService
    from backend.embeddings.qdrant_client import QdrantClientAdapter

    provider = SentenceTransformerProvider()
    _qdrant_client = QdrantClientAdapter(url="http://localhost:6333")
    _embedding_service = EmbeddingService(provider=provider, qdrant_client=_qdrant_client)

    # 2. Neo4j
    from backend.graph.neo4j_adapter import Neo4jAdapter

    uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    user = os.environ.get("NEO4J_USER", "neo4j")
    password = os.environ.get("NEO4J_PASSWORD", "password123")
    _neo4j_adapter = Neo4jAdapter(uri=uri, user=user, password=password)
    _neo4j_adapter.connect()

    # 3. RAG orchestrator (same wiring as test_graph_rag.py)
    from backend.rag.graph_expander import GraphContextExpander
    from backend.rag.context_builder import ContextBuilder
    from backend.rag.prompt_builder import PromptBuilder
    from backend.rag.synthesis import SynthesisService
    from backend.rag.orchestrator import RagOrchestrator
    from backend.rag.service import RagService

    expander = GraphContextExpander(neo4j_adapter=_neo4j_adapter)
    builder = ContextBuilder()
    prompt_builder = PromptBuilder()
    synthesis = SynthesisService()

    orchestrator = RagOrchestrator(
        expander=expander,
        builder=builder,
        prompt_builder=prompt_builder,
        synthesis=synthesis
    )
    _rag_service = RagService(orchestrator=orchestrator)

    # 4. Citations
    from backend.citations.source_tracker import SourceTracker
    from backend.citations.citation_builder import CitationBuilder
    from backend.citations.provenance import ProvenanceMapper
    from backend.citations.service import CitationService

    tracker = SourceTracker()
    cit_builder = CitationBuilder()
    mapper = ProvenanceMapper()
    _citation_service = CitationService(tracker=tracker, builder=cit_builder, mapper=mapper)

    _initialized = True
    logger.info("GraphRAG pipeline initialized successfully.")


# --- Endpoint ---

async def _legacy_ask(request: AskRequest):
    """
    End-to-end GraphRAG query:
    1. Embed query via SentenceTransformers
    2. Search Qdrant for relevant documents
    3. Expand knowledge graph via Neo4j
    4. Synthesize answer via Gemini
    5. Generate citations
    """
    try:
        _ensure_initialized()
    except Exception as e:
        logger.error("Failed to initialize GraphRAG pipeline: %s", type(e).__name__)
        raise HTTPException(status_code=503, detail="GraphRAG pipeline initialization failed")

    try:
        from backend.rag.models import RagRequest as RagRequestModel

        # Step 1: Embed the query
        query_vector = _embedding_service.embed_query(request.query)

        # Step 2: Search Qdrant
        retrieved_docs = _qdrant_client.search_embeddings(
            collection_name="company_brain_demo",
            query_vector=query_vector,
            tenant_id=request.tenant_id,
            top_k=3
        )

        # Step 3–4: Run the full RAG pipeline (graph expansion + Gemini synthesis)
        rag_request = RagRequestModel(query=request.query, tenant_id=request.tenant_id)
        response = _rag_service.run_graph_rag(
            request=rag_request,
            retrieved_chunks=retrieved_docs,
            seed_nodes=[]
        )

        # Step 5: Generate citations
        graph_context = response.context.graph_context
        retrieved_chunks = response.context.retrieved_chunks

        references = _citation_service.track_sources(
            retrieved_chunks=retrieved_chunks,
            nodes=graph_context.entities,
            edges=graph_context.relationships
        )

        citations = _citation_service.generate_citations(
            answer=response.answer,
            references=references
        )

        # Build sources list from citations
        seen_sources = []
        for cit in citations:
            for src in cit.sources:
                if src.type == "document" and src.source_id not in seen_sources:
                    seen_sources.append(src.source_id)

        sources = [
            SourceItem(index=idx + 1, document_id=src_id)
            for idx, src_id in enumerate(seen_sources)
        ]

        # Build entities list
        entities = [
            EntityItem(
                label=e.get("label", "Entity"),
                node_id=e.get("node_id", ""),
                properties=e.get("properties", {})
            )
            for e in graph_context.entities
        ]

        # Build relationships list
        relationships = [
            RelationshipItem(
                source_id=r.get("source_id", ""),
                target_id=r.get("target_id", ""),
                type=r.get("type", "")
            )
            for r in graph_context.relationships
        ]

        return AskResponse(
            answer=response.answer,
            sources=sources,
            entities=entities,
            relationships=relationships
        )

    except Exception as e:
        logger.error("GraphRAG pipeline error: %s", type(e).__name__)
        raise HTTPException(status_code=500, detail="GraphRAG pipeline error")


class SystemStats(BaseModel):
    vector_db: str
    graph_db: str
    llm: str
    embedding_model: str
    documents_count: int
    nodes_count: int
    relationships_count: int
    active_pipeline: str
    status: str


async def _legacy_stats():
    """
    Query Qdrant and Neo4j for actual document, node, and relationship counts.
    """
    try:
        _ensure_initialized()
    except Exception as e:
        logger.error("Failed to initialize database adapters: %s", type(e).__name__)
        return SystemStats(
            vector_db="Qdrant",
            graph_db="Neo4j",
            llm="Gemini 2.5 Flash",
            embedding_model="all-MiniLM-L6-v2",
            documents_count=0,
            nodes_count=0,
            relationships_count=0,
            active_pipeline="GraphRAG",
            status="OFFLINE"
        )

    # 1. Count Qdrant points (documents/chunks)
    documents_count = 0
    try:
        if _qdrant_client.collection_exists("company_brain_demo"):
            # Fetch points count
            res = _qdrant_client.client.count(collection_name="company_brain_demo", exact=True)
            documents_count = res.count
    except Exception as e:
        logger.warning("Error querying Qdrant count: %s", type(e).__name__)

    # 2. Count Neo4j elements
    nodes_count = 0
    relationships_count = 0
    try:
        with _neo4j_adapter.driver.session() as session:
            nodes_res = session.run("MATCH (n) RETURN count(n) as count").single()
            if nodes_res:
                nodes_count = nodes_res["count"]

            rels_res = session.run("MATCH ()-[r]->() RETURN count(r) as count").single()
            if rels_res:
                relationships_count = rels_res["count"]
    except Exception as e:
        logger.warning("Error querying Neo4j count: %s", type(e).__name__)

    return SystemStats(
        vector_db="Qdrant",
        graph_db="Neo4j",
        llm="Gemini 2.5 Flash",
        embedding_model="all-MiniLM-L6-v2",
        documents_count=documents_count,
        nodes_count=nodes_count,
        relationships_count=relationships_count,
        active_pipeline="GraphRAG",
        status="ONLINE"
    )


class GraphNodeInfo(BaseModel):
    id: str
    label: str
    type: str
    properties: dict = {}


class GraphEdgeInfo(BaseModel):
    source: str
    target: str
    type: str
    properties: dict = {}


class GraphTopologyResponse(BaseModel):
    nodes: list[GraphNodeInfo]
    edges: list[GraphEdgeInfo]


async def _legacy_graph():
    """
    Fetch all nodes and relationships directly from Neo4j to display in the UI.
    """
    try:
        _ensure_initialized()
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database not initialized")

    nodes = []
    edges = []

    try:
        with _neo4j_adapter.driver.session() as session:
            # Fetch nodes
            nodes_query = "MATCH (n) RETURN labels(n) as labels, n.node_id as id, properties(n) as props"
            nodes_res = session.run(nodes_query)
            for record in nodes_res:
                lbl = record["labels"][0] if record["labels"] else "Entity"
                nodes.append(GraphNodeInfo(
                    id=record["id"],
                    label=record["id"],  # Use ID as visual label
                    type=lbl.lower(),    # Return type lowercase for frontend color mapping
                    properties=record["props"] or {}
                ))

            # Fetch edges
            edges_query = "MATCH (n)-[r]->(m) RETURN n.node_id as source, m.node_id as target, type(r) as type, properties(r) as props"
            edges_res = session.run(edges_query)
            for record in edges_res:
                edges.append(GraphEdgeInfo(
                    source=record["source"],
                    target=record["target"],
                    type=record["type"],
                    properties=record["props"] or {}
                ))
    except Exception as e:
        logger.error("Error querying Neo4j graph: %s", type(e).__name__)
        raise HTTPException(status_code=500, detail="Error querying graph")

    return GraphTopologyResponse(nodes=nodes, edges=edges)


class SecureAskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


class EvidenceItem(BaseModel):
    document_id: UUID
    document_title: str
    chunk_id: UUID
    text: str
    start_offset: int
    end_offset: int
    score: float


@router.post("/search", response_model=list[EvidenceItem])
async def search_sources(request: SecureAskRequest, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    """Return inspectable source excerpts; no answer is synthesized."""
    from app.services.evidence_search import search_evidence
    try:
        return await search_evidence(db, identity.tenant.id, identity.user.id, request.query)
    except Exception as exc:
        logger.error("Evidence search failed: %s", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Source search is temporarily unavailable") from None


@router.post("/ask")
async def ask(request: SecureAskRequest, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    try:
        return await answer_question(db, identity.tenant.id, identity.user.id, request.query)
    except ModelUnavailable:
        raise HTTPException(status_code=503, detail="Answer generation is unavailable. You can still inspect matching sources.") from None
    except Exception as exc:
        logger.error("Grounded answer failed: %s", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Answer generation is temporarily unavailable") from None


@router.get("/stats")
async def get_stats(identity: Identity = Depends(get_current_identity)):
    raise HTTPException(status_code=503, detail="Workspace statistics are unavailable until data sources are tenant scoped")


@router.get("/graph")
async def get_graph(query: str = Query(default="", max_length=200), identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    from app.services.graph_intelligence import search_graph_evidence
    try:
        passages = await search_graph_evidence(db, identity.tenant.id, identity.user.id, query, limit=30)
    except Exception as exc:
        logger.error("Authorized graph lookup failed: %s", type(exc).__name__)
        raise HTTPException(status_code=503, detail="The workspace graph is temporarily unavailable") from None
    nodes = {}
    edges = []
    for passage in passages:
        source, target = passage["source_entity"], passage["related_entity"]
        nodes[source.casefold()] = {"id": source.casefold(), "label": source, "type": "entity"}
        nodes[target.casefold()] = {"id": target.casefold(), "label": target, "type": "entity"}
        edges.append({
            "source": source.casefold(), "target": target.casefold(),
            "relationship": passage["relationship"], "document_id": passage["document_id"],
            "chunk_id": passage["chunk_id"], "quote": passage["supporting_quote"],
            "version": passage["version"],
        })
    return {"nodes": list(nodes.values()), "edges": edges}

