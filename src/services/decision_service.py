import os
from typing import Optional

from sqlalchemy.orm import Session

from src.database.crud import RulingRepository
from src.models.orm_models import Ruling
from src.models.pydantic_models import RulingCreate, RulingUpdate, ParseOutcome, RulingStats
from src.parsing.text_parser import TextRulingParser


class RulingService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = RulingRepository(session)

    def add_ruling(self, data: RulingCreate) -> Ruling:
        record = Ruling(
            ruling_number=data.ruling_number,
            ruling_date=data.ruling_date,
            case_ref=data.case_ref,
            location=data.location,
            magistrate=data.magistrate,
            body_text=data.body_text,
        )
        return self.repo.save(record)

    def get_ruling(self, rid: int) -> Optional[Ruling]:
        return self.repo.fetch_by_id(rid)

    def list_rulings(self, offset: int = 0, max_results: int = 100) -> list[Ruling]:
        return self.repo.fetch_all(offset=offset, max_results=max_results)

    def modify_ruling(self, rid: int, data: RulingUpdate) -> Optional[Ruling]:
        updates = data.model_dump(exclude_unset=True)
        return self.repo.edit(rid, updates)

    def delete_ruling(self, rid: int) -> bool:
        return self.repo.remove(rid)

    def count_rulings(self) -> int:
        return self.repo.get_total_count()

    def lookup_by_keyword(self, keyword: str) -> list[Ruling]:
        return self.repo.search_text(keyword)

    def ingest_file(self, path: str) -> ParseOutcome:
        fname = os.path.basename(path)
        try:
            parsed = TextRulingParser.from_file(path)
            record = self.add_ruling(parsed)
            return ParseOutcome(filename=fname, ok=True, record=record)
        except Exception as exc:
            return ParseOutcome(filename=fname, ok=False, error_desc=str(exc))

    def ingest_folder(self, folder: str) -> tuple[list[ParseOutcome], RulingStats]:
        outcomes: list[ParseOutcome] = []
        issues: list[str] = []

        if not os.path.isdir(folder):
            return outcomes, RulingStats(
                total_count=0, parsed_ok=0, stored_count=0,
                issues=[f"Folder missing: {folder}"],
            )

        txt_files = [
            os.path.join(folder, f)
            for f in os.listdir(folder)
            if f.endswith(".txt")
        ]

        for fp in txt_files:
            outcome = self.ingest_file(fp)
            outcomes.append(outcome)
            if not outcome.ok and outcome.error_desc:
                issues.append(f"{outcome.filename}: {outcome.error_desc}")

        ok_count = sum(1 for o in outcomes if o.ok)

        stats = RulingStats(
            total_count=len(txt_files),
            parsed_ok=ok_count,
            stored_count=ok_count,
            issues=issues,
        )

        return outcomes, stats
