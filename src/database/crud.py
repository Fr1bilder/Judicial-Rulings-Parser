from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from src.models.orm_models import Ruling


class RulingRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, ruling: Ruling) -> Ruling:
        self.session.add(ruling)
        self.session.commit()
        self.session.refresh(ruling)
        return ruling

    def fetch_by_id(self, ruling_id: int) -> Optional[Ruling]:
        return self.session.query(Ruling).filter(Ruling.id == ruling_id).first()

    def fetch_all(self, offset: int = 0, max_results: int = 100) -> list[Ruling]:
        return (
            self.session.query(Ruling)
            .order_by(Ruling.id)
            .offset(offset)
            .limit(max_results)
            .all()
        )

    def search_by_case(self, case_ref: str) -> Optional[Ruling]:
        return (
            self.session.query(Ruling)
            .filter(Ruling.case_ref == case_ref)
            .first()
        )

    def filter_by_date(
        self, start: date, end: date
    ) -> list[Ruling]:
        return (
            self.session.query(Ruling)
            .filter(Ruling.ruling_date.between(start, end))
            .all()
        )

    def search_text(self, keyword: str) -> list[Ruling]:
        return (
            self.session.query(Ruling)
            .filter(Ruling.body_text.ilike(f"%{keyword}%"))
            .all()
        )

    def edit(self, ruling_id: int, changes: dict) -> Optional[Ruling]:
        ruling = self.fetch_by_id(ruling_id)
        if not ruling:
            return None
        for key, val in changes.items():
            if hasattr(ruling, key) and val is not None:
                setattr(ruling, key, val)
        self.session.commit()
        self.session.refresh(ruling)
        return ruling

    def remove(self, ruling_id: int) -> bool:
        ruling = self.fetch_by_id(ruling_id)
        if not ruling:
            return False
        self.session.delete(ruling)
        self.session.commit()
        return True

    def get_total_count(self) -> int:
        return self.session.query(Ruling).count()
