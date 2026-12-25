"""
The graph of events, patterns and prophecies, built from the main database with networkx.

A node is a pair such as ("event", 12). Edges are the recorded links; the order of events in
time is not one of them, or everything would be connected to everything.
"""

from typing import Any, Dict, List

import networkx as nx
from sqlalchemy.orm import Session

from app.models.chronology import ChronologyEvent, EventPattern, Pattern
from app.models.prophecy import ProphecyFulfillment, ProphecyText


class NoPath(Exception):
    """The two events are not connected."""


def build_graph(db: Session) -> nx.Graph:
    graph = nx.Graph()
    for event in db.query(ChronologyEvent):
        graph.add_node(("event", event.id), name=event.name, year=event.year_start,
                       event_type=event.event_type.value)  # fmt: skip
    for pattern in db.query(Pattern):
        graph.add_node(("pattern", pattern.id), name=pattern.name)
    for prophecy in db.query(ProphecyText):
        graph.add_node(("prophecy", prophecy.id), name=prophecy.reference, year=prophecy.year_declared)
    for link in db.query(EventPattern):
        graph.add_edge(("event", link.event_id), ("pattern", link.pattern_id), traditions=[])
    for link in db.query(ProphecyFulfillment):
        edge = (("event", link.event_id), ("prophecy", link.prophecy_id))
        if not graph.has_edge(*edge):
            graph.add_edge(*edge, traditions=[])
        tradition = link.interpretation.tradition if link.interpretation else None
        if tradition and tradition not in graph.edges[edge]["traditions"]:
            graph.edges[edge]["traditions"].append(tradition)
    return graph


def _nodes(graph: nx.Graph, kind: str) -> List:
    return [node for node in graph if node[0] == kind]


def links(graph: nx.Graph) -> List[Dict[str, Any]]:
    """Every recorded link, with the traditions that make it if it is to a prophecy."""
    rows = []
    for first, second, data in graph.edges(data=True):
        event, other = (first, second) if first[0] == "event" else (second, first)
        rows.append(
            {
                "event_id": event[1],
                "kind": other[0],
                "target_id": other[1],
                "traditions": data["traditions"],
            }
        )
    return rows


def stats(graph: nx.Graph) -> Dict[str, Any]:
    events = _nodes(graph, "event")
    linked = sum(graph.degree(event) > 0 for event in events)
    return {
        "events": len(events),
        "patterns": len(_nodes(graph, "pattern")),
        "prophecies": len(_nodes(graph, "prophecy")),
        "links": graph.number_of_edges(),
        "linked_events": linked,
    }


def most_linked_events(graph: nx.Graph, limit: int) -> List[Dict[str, Any]]:
    """Events by number of links. This measures how often this project uses them, no more."""
    rows = []
    for event in _nodes(graph, "event"):
        kinds = [other[0] for other in graph.neighbors(event)]
        if kinds:
            rows.append(
                {
                    "event_id": event[1],
                    **graph.nodes[event],
                    "patterns": kinds.count("pattern"),
                    "prophecies": kinds.count("prophecy"),
                    "links": len(kinds),
                }
            )
    return sorted(rows, key=lambda row: (-row["links"], row["year"]))[:limit]


def shared_events(graph: nx.Graph) -> List[Dict[str, Any]]:
    """Events that two or more prophecies are linked to."""
    rows = []
    for event in _nodes(graph, "event"):
        prophecies = sorted(
            graph.nodes[other]["name"] for other in graph.neighbors(event) if other[0] == "prophecy"
        )
        if len(prophecies) > 1:
            node = graph.nodes[event]
            rows.append(
                {"event_id": event[1], "name": node["name"], "year": node["year"], "prophecies": prophecies}
            )
    return sorted(rows, key=lambda row: row["year"])


def path(graph: nx.Graph, first: int, second: int) -> List[Dict[str, Any]]:
    """The shortest route between two events through the patterns and prophecies they share."""
    try:
        nodes = nx.shortest_path(graph, ("event", first), ("event", second))
    except (nx.NetworkXNoPath, nx.NodeNotFound) as error:
        raise NoPath(str(error)) from error
    return [
        {"kind": kind, "id": number, "name": graph.nodes[kind, number]["name"],
         "year": graph.nodes[kind, number].get("year")}
        for kind, number in nodes
    ]  # fmt: skip
