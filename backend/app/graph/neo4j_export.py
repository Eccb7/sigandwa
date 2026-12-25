"""
Optional copy of the graph in Neo4j, for exploring with Cypher or the Neo4j Browser.
Nothing else in the application needs it.
"""

from functools import lru_cache
from typing import Any, Dict, List, Optional

import networkx as nx
from neo4j import READ_ACCESS, Driver, GraphDatabase

from app.config import settings

LABELS = {"event": "Event", "pattern": "Pattern", "prophecy": "Prophecy"}
RELATIONSHIPS = {"pattern": "MATCHES_PATTERN", "prophecy": "LINKED_TO_PROPHECY"}


@lru_cache(maxsize=1)
def get_driver() -> Driver:
    return GraphDatabase.driver(
        settings.NEO4J_URI, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
    )


def export(driver: Driver, graph: nx.Graph) -> Dict[str, int]:
    """Replace this application's nodes in Neo4j with the current graph."""
    with driver.session() as session:
        for label in LABELS.values():
            session.run(
                f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS "
                f"FOR (n:{label}) REQUIRE n.id IS UNIQUE"
            ).consume()
        session.execute_write(_replace, graph)
    return {"nodes": graph.number_of_nodes(), "links": graph.number_of_edges()}


def _replace(tx, graph: nx.Graph) -> None:
    tx.run("MATCH (n) WHERE n:Event OR n:Pattern OR n:Prophecy DETACH DELETE n").consume()
    for kind, label in LABELS.items():
        rows = [
            {"id": node[1], **{k: v for k, v in data.items() if v is not None}}
            for node, data in graph.nodes(data=True)
            if node[0] == kind
        ]
        tx.run(f"UNWIND $rows AS row CREATE (n:{label}) SET n = row", rows=rows).consume()
    for kind, relationship in RELATIONSHIPS.items():
        rows = []
        for first, second, data in graph.edges(data=True):
            event, other = (first, second) if first[0] == "event" else (second, first)
            if other[0] == kind:
                rows.append({"event": event[1], "other": other[1], "traditions": data["traditions"]})
        tx.run(
            f"UNWIND $rows AS row MATCH (e:Event {{id: row.event}}), "
            f"(o:{LABELS[kind]} {{id: row.other}}) "
            f"CREATE (e)-[r:{relationship}]->(o) SET r.traditions = row.traditions",
            rows=rows,
        ).consume()


def read(driver: Driver, query: str, parameters: Optional[Dict] = None) -> List[Dict[str, Any]]:
    """Run a query that the server refuses if it writes."""
    with driver.session(default_access_mode=READ_ACCESS) as session:
        return session.execute_read(lambda tx: [r.data() for r in tx.run(query, parameters or {})])
