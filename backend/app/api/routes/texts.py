"""The King James Version and Ussher's Annals."""

from fastapi import APIRouter, HTTPException, Query

from app import corpus

router = APIRouter()


@router.get("/passage")
def get_passage(reference: str = Query(description='Such as "2 Kings 17:7-23"', max_length=100)):
    """Quote a passage of the Bible."""
    try:
        return corpus.passage(reference, limit=200)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/bible/search")
def search_bible(q: str = Query(min_length=2, max_length=200), limit: int = Query(20, ge=1, le=100)):
    """Verses that best match the words, best first."""
    return corpus.bible_index().search(q, limit)


@router.get("/annals")
def list_annals(
    q: str = Query("", max_length=200),
    year_start: int = Query(-4004, description="Negative for BC"),
    year_end: int = Query(73),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """Entries of the Annals by year, or best match first when q is given."""
    return corpus.annals(year_start, year_end, q, limit, offset)


@router.get("/annals/{number}")
def get_annals_entry(number: int):
    entry = corpus.annals_entry(number)
    if not entry:
        raise HTTPException(status_code=404, detail="No such entry")
    return entry
