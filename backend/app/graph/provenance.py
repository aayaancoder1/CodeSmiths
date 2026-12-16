"""Conservative, passage-backed relationship extraction and Neo4j storage."""

import re
import logging
from time import perf_counter
from dataclasses import dataclass
from uuid import UUID

from neo4j import GraphDatabase

from app.config.config import settings

logger = logging.getLogger(__name__)


WORD = r"[A-Z][\w-]{1,79}(?:\.[\w-]+)*"
TERM = rf"(?:`[^`\n]{{2,80}}`|{WORD}(?:\s+{WORD}){{0,2}})"
RELATION = re.compile(
    rf"(?<![\w`])(?P<source>{TERM})\s+"
    r"(?P<verb>depends on|is owned by|owns|uses|calls|references|resolves)\s+"
    rf"(?P<target>{TERM})(?![\w`])"
)
PREDICATES = {
    "depends on": "DEPENDS_ON", "is owned by": "OWNED_BY", "owns": "OWNS",
    "uses": "USES", "calls": "CALLS", "references": "REFERENCES", "resolves": "RESOLVES",
}


@dataclass(frozen=True)
class SupportedRelation:
    source: str
    target: str
    predicate: str
    quote: str
    start_offset: int
    end_offset: int


def extract_supported_relations(text: str) -> list[SupportedRelation]:
    """Record only an explicit relationship expressed in one source span."""
    matches = []
    for match in RELATION.finditer(text):
        source = match.group("source").strip("` ")
        target = match.group("target").strip("` ")
        if (source.casefold() == target.casefold()
                or source.split()[0].casefold() in {"the", "a", "an", "this", "that"}
                or target.split()[0].casefold() in {"the", "a", "an", "this", "that"}):
            continue
        matches.append(SupportedRelation(
            source, target, PREDICATES[match.group("verb")],
            match.group(0), match.start(), match.end(),
        ))
    return matches


def graph_driver():
    if not settings.NEO4J_PASSWORD:
        raise RuntimeError("Neo4j password is not configured")
    return GraphDatabase.driver(
        settings.NEO4J_URI,
        auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
    )


def index_job_graph(job, chunks: list) -> int:
    with graph_driver() as driver:
        return replace_document_graph(driver, job.tenant_id, job.document_id, job.version, chunks)


def delete_job_graph(job) -> None:
    with graph_driver() as driver:
        delete_document_graph(driver, job.tenant_id, job.document_id)


def replace_document_graph(driver, tenant_id: UUID, document_id: UUID, version: int, chunks: list) -> int:
    """Replace one document's generated relationships in one graph transaction."""
    started = perf_counter()
    relations = [
        (chunk, relation)
        for chunk in chunks
        for relation in extract_supported_relations(chunk.text)
    ]
    extract_seconds = perf_counter() - started
    with driver.session(database="neo4j") as session:
        session.run(
            "CREATE CONSTRAINT knowledge_entity_tenant_key IF NOT EXISTS "
            "FOR (entity:KnowledgeEntity) REQUIRE (entity.tenant_id, entity.key) IS UNIQUE"
        ).consume()
        def write(tx):
            tx.run(
                "MATCH (:KnowledgeEntity {tenant_id:$tenant})-[r:SUPPORTED_RELATION {tenant_id:$tenant, document_id:$document}]->(:KnowledgeEntity) DELETE r",
                tenant=str(tenant_id), document=str(document_id),
            ).consume()
            for chunk, relation in relations:
                tx.run(
                    "MERGE (source:KnowledgeEntity {tenant_id:$tenant, key:$source_key}) "
                    "ON CREATE SET source.name=$source_name "
                    "MERGE (target:KnowledgeEntity {tenant_id:$tenant, key:$target_key}) "
                    "ON CREATE SET target.name=$target_name "
                    "MERGE (source)-[r:SUPPORTED_RELATION {tenant_id:$tenant, document_id:$document, chunk_id:$chunk, predicate:$predicate, start_offset:$start}]->(target) "
                    "SET r.version=$version, r.quote=$quote, r.end_offset=$end",
                    tenant=str(tenant_id), document=str(document_id), version=version,
                    chunk=str(chunk.id), source_key=relation.source.casefold(),
                    target_key=relation.target.casefold(), source_name=relation.source,
                    target_name=relation.target, predicate=relation.predicate,
                    start=chunk.start_offset + relation.start_offset,
                    end=chunk.start_offset + relation.end_offset,
                    quote=relation.quote,
                ).consume()
        session.execute_write(write)
    logger.info("graph_stage chunks=%d relations=%d extraction_seconds=%.3f neo4j_seconds=%.3f",
                len(chunks), len(relations), extract_seconds, perf_counter() - started - extract_seconds)
    return len(relations)


def delete_document_graph(driver, tenant_id: UUID, document_id: UUID) -> None:
    with driver.session(database="neo4j") as session:
        session.run(
            "MATCH (:KnowledgeEntity {tenant_id:$tenant})-[r:SUPPORTED_RELATION {tenant_id:$tenant, document_id:$document}]->(:KnowledgeEntity) DELETE r",
            tenant=str(tenant_id), document=str(document_id),
        ).consume()


def related_passages(driver, tenant_id: UUID, query: str, limit: int = 30) -> list[dict]:
    with driver.session(database="neo4j") as session:
        return [dict(record) for record in session.run(
            "MATCH (source:KnowledgeEntity {tenant_id:$tenant})-[r:SUPPORTED_RELATION {tenant_id:$tenant}]->(target:KnowledgeEntity {tenant_id:$tenant}) "
            "WHERE ($query_text = '' OR $query_text CONTAINS source.key OR $query_text CONTAINS target.key) "
            "RETURN source.name AS source, target.name AS target, r.predicate AS predicate, "
            "r.quote AS quote, r.chunk_id AS chunk_id, r.document_id AS document_id, r.version AS version, "
            "r.start_offset AS start_offset, r.end_offset AS end_offset "
            "LIMIT $limit",
            tenant=str(tenant_id), query_text=query.casefold(), limit=limit,
        )]
