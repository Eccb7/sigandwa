"""Request and response shapes for the timeline."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.chronology import ChronologyEra, EventType


class EventBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    year_start: int = Field(description="Negative for BC, positive for AD")
    year_end: Optional[int] = Field(None, description="Only for events that lasted years")
    year_start_min: Optional[int] = Field(None, description="Earliest possible start")
    year_start_max: Optional[int] = Field(None, description="Latest possible start")
    year_end_min: Optional[int] = None
    year_end_max: Optional[int] = None
    era: ChronologyEra
    event_type: EventType
    biblical_source: Optional[str] = Field(None, max_length=255)
    historical_source: Optional[str] = None


class EventCreate(EventBase):
    @field_validator(
        "year_start", "year_end", "year_start_min", "year_start_max", "year_end_min", "year_end_max"
    )
    @classmethod
    def reject_year_zero(cls, value: Optional[int]) -> Optional[int]:
        if value == 0:
            raise ValueError("There is no year 0: use -1 for 1 BC or 1 for AD 1")
        return value


class EventResponse(EventBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: Optional[str] = None
    chronology: Optional[str] = Field(None, description="Which chronology the years follow")


class SourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    title: str
    author: Optional[str] = None
    year: Optional[int] = None
    kind: str
    url: Optional[str] = None
    license: Optional[str] = None
    note: Optional[str] = None


class DateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    chronology: str
    year_start: int
    year_end: Optional[int] = None
    year_min: Optional[int] = None
    year_max: Optional[int] = None
    basis: Optional[str] = None
    annals_entry: Optional[int] = None
    annals_text: Optional[str] = None
    source: SourceResponse


class StatementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tradition: Optional[str] = None
    statement: str
    citation: Optional[str] = None
    source: Optional[SourceResponse] = None


class EventDetailResponse(EventResponse):
    dates: List[DateResponse]
    text: List[Dict[str, Any]] = Field(description="What the Bible says, quoted")
    interpretations: List[StatementResponse] = Field(description="How traditions read it")
    evidence: List[StatementResponse] = Field(description="What sources outside the Bible show")
    prophecies: List[Dict[str, Any]]


class TimelineSummaryResponse(BaseModel):
    total_events: int
    era_distribution: Dict[str, int]
    type_distribution: Dict[str, int]
    year_range: Dict[str, Optional[int]]
