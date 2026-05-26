from datetime import date
from sqlalchemy import Column, Integer, String, Date, Text
from src.database.connection import BaseTable


class Ruling(BaseTable):
    __tablename__ = "rulings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ruling_number = Column(String(255), nullable=True)
    ruling_date = Column(Date, nullable=True)
    case_ref = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    magistrate = Column(String(255), nullable=True)
    body_text = Column(Text, nullable=True)

    def __repr__(self) -> str:
        return (
            f"Ruling(id={self.id}, case_ref={self.case_ref!r}, "
            f"ruling_date={self.ruling_date})"
        )
