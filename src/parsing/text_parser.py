from datetime import date
from typing import Optional

from src.models.pydantic_models import RulingCreate
from src.parsing.patterns import (
    CASE_REF_PATTERN,
    RULING_DATE_MAIN,
    FALLBACK_DATE,
    CITY_PATTERN,
    COURT_PATTERN,
    MAGISTRATE_PATTERN,
    RULING_NUM_PATTERN,
)

MONTH_TRANSLATION = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
}


def _to_date(day: str, month_word: str, year: str) -> Optional[date]:
    month_num = MONTH_TRANSLATION.get(month_word.lower())
    if month_num is None:
        return None
    try:
        return date(int(year), month_num, int(day))
    except (ValueError, OverflowError):
        return None


class TextRulingParser:
    def __init__(self, raw_text: str):
        self.raw_text = raw_text

    def extract_case_ref(self) -> Optional[str]:
        m = CASE_REF_PATTERN.search(self.raw_text)
        return m.group(1).strip() if m else None

    def extract_ruling_date(self) -> Optional[date]:
        m = RULING_DATE_MAIN.search(self.raw_text)
        if m:
            result = _to_date(m.group(1), m.group(2), m.group(3))
            if result:
                return result
        m = FALLBACK_DATE.search(self.raw_text)
        if m:
            return _to_date(m.group(1), m.group(2), m.group(3))
        return None

    def extract_location(self) -> Optional[str]:
        m = CITY_PATTERN.search(self.raw_text)
        if m:
            return m.group(1)
        m = COURT_PATTERN.search(self.raw_text)
        if m:
            for g in m.groups():
                if g:
                    return g.strip()
        return None

    def extract_magistrate(self) -> Optional[str]:
        m = MAGISTRATE_PATTERN.search(self.raw_text)
        return m.group(1).strip() if m else None

    def extract_ruling_number(self) -> Optional[str]:
        m = RULING_NUM_PATTERN.search(self.raw_text)
        return m.group(1).strip() if m else None

    def parse(self) -> RulingCreate:
        return RulingCreate(
            case_ref=self.extract_case_ref(),
            ruling_date=self.extract_ruling_date(),
            location=self.extract_location(),
            magistrate=self.extract_magistrate(),
            ruling_number=self.extract_ruling_number(),
            body_text=self.raw_text,
        )

    @staticmethod
    def from_file(filepath: str) -> RulingCreate:
        with open(filepath, "r", encoding="utf-8") as fh:
            content = fh.read()
        return TextRulingParser(content).parse()
