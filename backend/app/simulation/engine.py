"""
Simulation Engine - compares current indicators and past events with pattern templates.

Nothing here has been calibrated against historical outcomes. The engine therefore
reports what it measured and what it could not, and gives no risk level, likelihood
or confidence figure.
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Optional, Any
from datetime import datetime
import statistics

from app.models.simulation import WorldIndicator, SimulationScenario
from app.models.chronology import ChronologyEvent, Pattern
from app.models.prophecy import FulfillmentType, ProphecyText, ProphecyFulfillment
from app.patterns.library import PatternLibrary
from app.prophecy.library import ProphecyLibrary
from app.chronology.years import add_years, years_between
from app.simulation.indicator_map import PRECONDITION_INDICATORS, PRESENT_THRESHOLD
from app.textmatch import contains_term


class SimulationEngine:
    """
    Biblical Cliodynamic simulation engine.
    Relates pattern templates to indicators, past events and prophecies.
    """

    NOT_ASSESSED = "not_assessed"

    # Fewer events than this say nothing useful about a recurrence interval.
    MIN_INSTANCES_FOR_INTERVAL = 5

    def __init__(self, db: Session):
        """Initialize the simulation engine with database session."""
        self.db = db
        self.pattern_library = PatternLibrary(db)
        self.prophecy_library = ProphecyLibrary(db)

    def assess_current_indicators(
        self, indicator_category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Assess current world indicators and their implications.

        Args:
            indicator_category: Filter by category (political, economic, military, social, religious)

        Returns:
            Dictionary with indicator analysis
        """
        query = self.db.query(WorldIndicator)

        if indicator_category:
            query = query.filter(WorldIndicator.category == indicator_category)

        indicators = query.order_by(WorldIndicator.timestamp.desc()).all()

        if not indicators:
            return {
                "total_indicators": 0,
                "categories": {},
                "by_category": {},
                "latest_timestamp": None,
            }

        # Group by category
        by_category = {}
        for indicator in indicators:
            category = indicator.category
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(
                {
                    "name": indicator.indicator_name,
                    "value": indicator.value,
                    "description": indicator.description,
                    "data_source": indicator.data_source,
                    "extra_data": indicator.extra_data,
                    "timestamp": indicator.timestamp.isoformat() if indicator.timestamp else None,
                }
            )

        return {
            "total_indicators": len(indicators),
            "categories": {cat: len(inds) for cat, inds in by_category.items()},
            "by_category": by_category,
            "latest_timestamp": indicators[0].timestamp.isoformat()
            if indicators[0].timestamp
            else None,
        }

    def _indicator_strengths(
        self, indicator_ids: Optional[List[int]] = None
    ) -> Dict[str, Optional[float]]:
        """
        Position of each indicator on its own declared scale, from 0 to 1.

        Uses the latest reading of each indicator. None means that the reading cannot be
        placed on a scale (for example a raw head count with no agreed minimum and maximum).
        """
        query = self.db.query(WorldIndicator)
        if indicator_ids is not None:
            query = query.filter(WorldIndicator.id.in_(indicator_ids))

        strengths: Dict[str, Optional[float]] = {}
        for ind in query.order_by(WorldIndicator.timestamp, WorldIndicator.id):
            scale = ind.extra_data if isinstance(ind.extra_data, dict) else {}
            low, high = scale.get("scale_min"), scale.get("scale_max")
            if ind.value is None or low is None or high is None or high <= low:
                strengths[ind.indicator_name] = None
            else:
                strengths[ind.indicator_name] = min(max((ind.value - low) / (high - low), 0.0), 1.0)
        return strengths

    def detect_pattern_preconditions(
        self, pattern_id: int, indicator_ids: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Check which of a pattern's preconditions the indicators show.

        Args:
            pattern_id: Pattern ID to check
            indicator_ids: Use only these indicators (default: all)

        Returns:
            Each precondition as matched, missing or unmeasured. match_score is the mean
            strength of the measured ones, or None if nothing was measured.
        """
        pattern = self.pattern_library.get_pattern_by_id(pattern_id)
        if not pattern:
            return {"error": "Pattern not found"}

        strengths = self._indicator_strengths(indicator_ids)
        matched, missing, unmeasured, evidence = [], [], [], []

        for precondition in pattern.preconditions or []:
            readings = {
                name: strengths[name]
                for name in PRECONDITION_INDICATORS.get(precondition, [])
                if strengths.get(name) is not None
            }
            if not readings:
                unmeasured.append(precondition)
                continue

            strength = statistics.mean(readings.values())
            evidence.append(
                {"precondition": precondition, "strength": strength, "indicators": readings}
            )
            (matched if strength >= PRESENT_THRESHOLD else missing).append(precondition)

        total = len(pattern.preconditions or [])
        return {
            "pattern_id": pattern_id,
            "pattern_name": pattern.name,
            "pattern_type": pattern.pattern_type,
            "total_preconditions": total,
            "matched_preconditions": matched,
            "missing_preconditions": missing,
            "unmeasured_preconditions": unmeasured,
            "coverage": len(evidence) / total if total else 0.0,
            "match_score": statistics.mean(e["strength"] for e in evidence) if evidence else None,
            "evidence": evidence,
            "risk_level": self.NOT_ASSESSED,
            "typical_duration_years": pattern.typical_duration_years,
        }

    def find_historical_analogs(self, current_conditions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find historical events analogous to current conditions.

        Args:
            current_conditions: Dictionary of current condition keywords/categories

        Returns:
            List of analogous historical events with similarity scores
        """
        keywords = current_conditions.get("keywords", [])
        categories = {c.lower() for c in current_conditions.get("categories", [])}

        if not keywords and not categories:
            return []

        events = self.db.query(ChronologyEvent).order_by(ChronologyEvent.year_start).all()
        if categories:
            events = [e for e in events if e.event_type.value in categories]
        analogs = []

        for event in events:
            search_text = f"{event.name} {event.description or ''}"
            matched_keywords = [kw for kw in keywords if contains_term(search_text, kw)]

            if matched_keywords or not keywords:
                # With no keywords there is nothing to rank by: events only share a category.
                similarity = len(matched_keywords) / len(keywords) if keywords else 0.0

                analogs.append(
                    {
                        "event_id": event.id,
                        "name": event.name,
                        "year_start": event.year_start,
                        "era": event.era.value if event.era else None,
                        "description": event.description,
                        "similarity_score": similarity,
                        "matched_keywords": matched_keywords,
                    }
                )

        # Sort by similarity descending
        analogs.sort(key=lambda a: a["similarity_score"], reverse=True)

        return analogs[:10]  # Return top 10

    def project_pattern_trajectory(
        self, pattern_id: int, current_year: int = 2026
    ) -> Dict[str, Any]:
        """
        Describe the spacing of a pattern's past occurrences.

        This is a description of the linked events, not a forecast: whether the pattern
        recurs at regular intervals at all has not been tested.

        Args:
            pattern_id: Pattern ID to describe
            current_year: Year to measure the time since the last occurrence from
        """
        pattern = self.pattern_library.get_pattern_by_id(pattern_id)
        if not pattern:
            return {"error": "Pattern not found"}

        analysis = self.pattern_library.analyze_pattern_recurrence(pattern_id)
        count = analysis["total_instances"]

        if count < self.MIN_INSTANCES_FOR_INTERVAL:
            return {
                "pattern_id": pattern_id,
                "pattern_name": pattern.name,
                "projection": (
                    f"Insufficient historical data: {count} linked event(s), at least "
                    f"{self.MIN_INSTANCES_FOR_INTERVAL} needed"
                ),
            }

        avg_interval = analysis["average_interval_years"]
        last_occurrence = analysis["most_recent_occurrence"]
        next_at_average = add_years(last_occurrence, round(avg_interval))

        return {
            "pattern_id": pattern_id,
            "pattern_name": pattern.name,
            "pattern_type": pattern.pattern_type,
            "historical_instances": count,
            "average_interval_years": avg_interval,
            "interval_stdev_years": analysis["interval_stdev_years"],
            "last_occurrence": last_occurrence,
            "years_since_last": years_between(last_occurrence, current_year),
            "next_at_average_interval": next_at_average,
            "average_interval_already_passed": next_at_average < current_year,
            "note": (
                "Spacing of the events linked in this database. "
                "Not calibrated and not a prediction."
            ),
        }

    def create_scenario(
        self,
        name: str,
        description: str,
        indicator_ids: Optional[List[int]] = None,
        pattern_ids: Optional[List[int]] = None,
        assumptions: Optional[Dict[str, Any]] = None,
    ) -> SimulationScenario:
        """
        Create a new simulation scenario.

        Args:
            name: Scenario name
            description: Scenario description
            indicator_ids: List of indicator IDs to include
            pattern_ids: List of pattern IDs to consider
            assumptions: Additional assumptions

        Returns:
            Created SimulationScenario instance
        """
        # Gather input indicators
        input_indicators = []
        if indicator_ids:
            for ind_id in indicator_ids:
                indicator = self.db.query(WorldIndicator).filter(WorldIndicator.id == ind_id).first()
                if indicator:
                    input_indicators.append(
                        {
                            "id": indicator.id,
                            "name": indicator.indicator_name,
                            "category": indicator.category,
                            "value": indicator.value,
                            "description": indicator.description,
                        }
                    )

        # Match patterns
        matched_patterns = []
        if pattern_ids:
            for pat_id in pattern_ids:
                precondition_match = self.detect_pattern_preconditions(pat_id, indicator_ids)
                if precondition_match.get("matched_preconditions"):
                    matched_patterns.append(precondition_match)

        # Generate trajectory
        trajectory = self._generate_scenario_trajectory(matched_patterns)

        # Create scenario
        scenario = SimulationScenario(
            name=name,
            description=description,
            input_indicators=input_indicators,
            assumptions=assumptions or {},
            matched_patterns=matched_patterns,
            trajectory=trajectory,
            confidence_score=None,  # nothing here has been calibrated
            created_at=datetime.utcnow(),
        )

        self.db.add(scenario)
        self.db.commit()
        self.db.refresh(scenario)

        return scenario

    def get_all_scenarios(self) -> List[SimulationScenario]:
        """Get all simulation scenarios."""
        return self.db.query(SimulationScenario).order_by(SimulationScenario.created_at.desc()).all()

    def get_scenario_by_id(self, scenario_id: int) -> Optional[SimulationScenario]:
        """Get a specific scenario by ID."""
        return (
            self.db.query(SimulationScenario).filter(SimulationScenario.id == scenario_id).first()
        )

    def analyze_prophetic_timeline(self) -> Dict[str, Any]:
        """
        Summarise which prophecies are linked to events in the database.

        Returns:
            Dictionary with prophetic analysis
        """
        prophecies = self.prophecy_library.get_all_prophecies()

        pending_count = 0
        partial_count = 0
        complete_count = 0

        pending_prophecies = []
        partial_prophecies = []

        for prophecy in prophecies:
            fulfillments = self.prophecy_library.get_fulfillments(prophecy.id)

            if not fulfillments:
                pending_count += 1
                pending_prophecies.append(
                    {
                        "id": prophecy.id,
                        "reference": prophecy.reference,
                        "prophecy_type": prophecy.prophecy_type,
                        "year_declared": prophecy.year_declared,
                        "elements": prophecy.elements,
                    }
                )
            else:
                unlinked = self._elements_without_complete_link(prophecy, fulfillments)
                has_complete = any(
                    f.fulfillment_type == FulfillmentType.COMPLETE for f in fulfillments
                )

                if unlinked or not has_complete:
                    partial_count += 1
                    partial_prophecies.append(
                        {
                            "id": prophecy.id,
                            "reference": prophecy.reference,
                            "fulfillments": len(fulfillments),
                            "types": [f.fulfillment_type.value for f in fulfillments],
                            "elements_without_complete_link": unlinked,
                        }
                    )
                else:
                    complete_count += 1

        return {
            "total_prophecies": len(prophecies),
            "complete": complete_count,
            "partial": partial_count,
            "pending": pending_count,
            "pending_prophecies": pending_prophecies,
            "partial_prophecies": partial_prophecies,
            "eschatological_outlook": (
                f"In this database {complete_count} of {len(prophecies)} prophecies have every "
                f"element linked to an event, {partial_count} have some, and {pending_count} have "
                "none. This describes how complete the data is, not the state of the world."
            ),
        }

    @staticmethod
    def _elements_without_complete_link(
        prophecy: ProphecyText, fulfillments: List[ProphecyFulfillment]
    ) -> List[str]:
        """IDs of a prophecy's elements that no COMPLETE fulfillment covers."""
        elements = prophecy.elements if isinstance(prophecy.elements, list) else []
        ids = [e["id"] for e in elements if isinstance(e, dict) and "id" in e]
        covered = {
            element
            for f in fulfillments
            if f.fulfillment_type == FulfillmentType.COMPLETE
            for element in f.elements_fulfilled or []
        }
        return [i for i in ids if i not in covered]

    def calculate_civilization_risk_score(self) -> Dict[str, Any]:
        """
        Compare the current indicators with every pattern.

        No overall score is given. A meaningful one needs a model tested on past outcomes,
        which does not exist yet, so overall_risk_score is None.
        """
        patterns = self.pattern_library.get_all_patterns()
        results = [self.detect_pattern_preconditions(p.id) for p in patterns]
        measured = [r for r in results if r["match_score"] is not None]
        measured.sort(key=lambda r: (r["coverage"], r["match_score"]), reverse=True)

        return {
            "overall_risk_score": None,
            "risk_level": self.NOT_ASSESSED,
            "message": (
                "No overall risk score: the patterns have not been tested against historical "
                "outcomes. Shown below is how far the current indicators match each pattern."
            ),
            "total_patterns_assessed": len(patterns),
            "patterns_with_matches": sum(1 for r in measured if r["matched_preconditions"]),
            "patterns_not_measurable": [
                r["pattern_name"] for r in results if r["match_score"] is None
            ],
            "top_risks": measured[:5],
        }

    # Private helper methods

    def _generate_scenario_trajectory(
        self, matched_patterns: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """List the outcomes that the matched patterns describe, without inventing dates."""
        if not matched_patterns:
            return {"message": "No patterns matched", "projected_outcomes": []}

        outcomes = []
        for match in matched_patterns:
            pattern = self.pattern_library.get_pattern_by_id(match["pattern_id"])
            outcomes.extend(pattern.outcomes or [])

        return {
            "message": "Outcomes named in the matched templates. No timing or probability implied.",
            "projected_outcomes": list(dict.fromkeys(outcomes)),
        }
