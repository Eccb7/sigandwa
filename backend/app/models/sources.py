"""
Where the timeline comes from: sources, dates in each chronology, statements in layers, and
readings of prophecy.
"""

from sqlalchemy import JSON, Column, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Source(Base):
    """A book, inscription, document or data set that a statement rests on."""

    __tablename__ = "sources"

    id = Column(Integer, primary_key=True)
    key = Column(String(50), nullable=False, unique=True)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=True)
    year = Column(Integer, nullable=True)
    kind = Column(String(50), nullable=False)  # scripture, chronicle, ancient, scholarship...
    url = Column(String(500), nullable=True)
    license = Column(String(255), nullable=True)
    note = Column(Text, nullable=True)


class EventDate(Base):
    """The date of an event in one chronology."""

    __tablename__ = "event_dates"
    __table_args__ = (UniqueConstraint("event_id", "chronology"),)

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("chronology_events.id"), nullable=False)
    chronology = Column(String(20), nullable=False)  # ussher or modern
    year_start = Column(Integer, nullable=False)
    year_end = Column(Integer, nullable=True)
    year_min = Column(Integer, nullable=True)
    year_max = Column(Integer, nullable=True)
    basis = Column(Text, nullable=True)  # how the date is known
    annals_entry = Column(Integer, nullable=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)

    source = relationship("Source")


class EventStatement(Base):
    """
    Something said about an event, kept in its own layer: "evidence" is what sources outside
    the Bible show, "interpretation" is how a tradition reads it. What the Bible says is not
    stored here: it is quoted from the verses.
    """

    __tablename__ = "event_statements"

    id = Column(Integer, primary_key=True)
    event_id = Column(
        Integer, ForeignKey("chronology_events.id"), nullable=False, index=True
    )
    layer = Column(String(20), nullable=False)
    tradition = Column(String(100), nullable=True)
    statement = Column(Text, nullable=False)
    citation = Column(String(255), nullable=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)

    source = relationship("Source")


class ProphecyInterpretation(Base):
    """How one tradition reads a prophecy. Its links to events are ProphecyFulfillment rows."""

    __tablename__ = "prophecy_interpretations"
    __table_args__ = (UniqueConstraint("prophecy_id", "tradition"),)

    id = Column(Integer, primary_key=True)
    prophecy_id = Column(Integer, ForeignKey("prophecy_texts.id"), nullable=False)
    tradition = Column(String(100), nullable=False)
    summary = Column(Text, nullable=False)
    spans = Column(JSON, nullable=False)  # periods of years this reading counts
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)

    source = relationship("Source")
    prophecy = relationship("ProphecyText", back_populates="interpretations")
    links = relationship("ProphecyFulfillment", back_populates="interpretation")
