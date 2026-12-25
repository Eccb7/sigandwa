"""Links between events, patterns and prophecies, and the optional copy in Neo4j."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from neo4j.exceptions import ClientError, DriverError, Neo4jError
from sqlalchemy.orm import Session

from app.api.security import require_admin
from app.database import get_db
from app.graph import analysis, neo4j_export

router = APIRouter()


def get_graph(db: Session = Depends(get_db)):
    return analysis.build_graph(db)


@router.get("/stats")
def get_stats(graph=Depends(get_graph)):
    return analysis.stats(graph)


@router.get("/links")
def get_links(graph=Depends(get_graph)):
    """Every recorded link between an event and a pattern or prophecy."""
    return analysis.links(graph)


@router.get("/most-linked-events")
def get_most_linked_events(limit: int = Query(10, ge=1, le=50), graph=Depends(get_graph)):
    """Events by number of links. This shows how often this project uses an event, no more."""
    return analysis.most_linked_events(graph, limit)


@router.get("/shared-events")
def get_shared_events(graph=Depends(get_graph)):
    """Events that two or more prophecies are linked to."""
    return analysis.shared_events(graph)


@router.get("/path")
def get_path(event1_id: int, event2_id: int, graph=Depends(get_graph)):
    """The shortest route between two events through shared patterns and prophecies."""
    try:
        return analysis.path(graph, event1_id, event2_id)
    except analysis.NoPath as error:
        raise HTTPException(status_code=404, detail="These events are not connected") from error


@router.post("/neo4j/export", dependencies=[Depends(require_admin)])
def export_to_neo4j(graph=Depends(get_graph)):
    """Copy the graph to Neo4j. Requires the X-Admin-Key header."""
    return _neo4j(lambda driver: neo4j_export.export(driver, graph))


@router.post("/neo4j/query", dependencies=[Depends(require_admin)])
def query_neo4j(query: str = Body(), parameters: Optional[Dict[str, Any]] = Body(None)):
    """Run a read-only Cypher query on the copy. Requires the X-Admin-Key header."""
    return _neo4j(lambda driver: neo4j_export.read(driver, query, parameters))


def _neo4j(action):
    try:
        return action(neo4j_export.get_driver())
    except ClientError as error:
        raise HTTPException(status_code=400, detail=f"Neo4j refused: {error.message}") from error
    except (DriverError, Neo4jError) as error:
        raise HTTPException(status_code=503, detail="Neo4j is not reachable") from error
