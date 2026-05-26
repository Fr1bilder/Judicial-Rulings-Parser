from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.database.connection import get_db
from src.models.pydantic_models import (
    RulingCreate, RulingResponse, RulingUpdate,
    ParseOutcome, RulingStats,
)
from src.services.decision_service import RulingService
from src.settings import cfg

router = APIRouter(prefix="/api/v1", tags=["rulings"])


def get_svc(db: Session = Depends(get_db)) -> RulingService:
    return RulingService(db)


@router.get("/rulings", response_model=list[RulingResponse])
def list_rulings(
    offset: int = Query(0, ge=0),
    max_results: int = Query(100, ge=1, le=500),
    svc: RulingService = Depends(get_svc),
):
    return svc.list_rulings(offset=offset, max_results=max_results)


@router.get("/rulings/{rid}", response_model=RulingResponse)
def get_ruling(rid: int, svc: RulingService = Depends(get_svc)):
    record = svc.get_ruling(rid)
    if not record:
        raise HTTPException(status_code=404, detail="Ruling not found")
    return record


@router.post("/rulings", response_model=RulingResponse, status_code=201)
def create_ruling(data: RulingCreate, svc: RulingService = Depends(get_svc)):
    return svc.add_ruling(data)


@router.put("/rulings/{rid}", response_model=RulingResponse)
def update_ruling(rid: int, data: RulingUpdate, svc: RulingService = Depends(get_svc)):
    record = svc.modify_ruling(rid, data)
    if not record:
        raise HTTPException(status_code=404, detail="Ruling not found")
    return record


@router.delete("/rulings/{rid}", status_code=204)
def delete_ruling(rid: int, svc: RulingService = Depends(get_svc)):
    removed = svc.delete_ruling(rid)
    if not removed:
        raise HTTPException(status_code=404, detail="Ruling not found")


@router.get("/stats", response_model=RulingStats)
def get_stats(svc: RulingService = Depends(get_svc)):
    total = svc.count_rulings()
    return RulingStats(
        total_count=total, parsed_ok=total, stored_count=total, issues=[],
    )


@router.get("/search", response_model=list[RulingResponse])
def search_rulings(
    q: str = Query(..., min_length=1, description="Search keyword"),
    svc: RulingService = Depends(get_svc),
):
    return svc.lookup_by_keyword(q)


@router.post("/parse/file", response_model=ParseOutcome)
def parse_single_file(
    path: str = Query(..., description="Path to .txt file"),
    svc: RulingService = Depends(get_svc),
):
    import os
    if not os.path.isfile(path):
        raise HTTPException(status_code=400, detail=f"File not found: {path}")
    return svc.ingest_file(path)


@router.post("/parse/folder", response_model=dict)
def parse_folder(
    folder: Optional[str] = Query(None, description="Path to folder with .txt files"),
    svc: RulingService = Depends(get_svc),
):
    target = folder or cfg.rulings_dir
    outcomes, stats = svc.ingest_folder(target)
    return {
        "stats": stats.model_dump(),
        "results": [o.model_dump() for o in outcomes],
    }
