from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from src.settings import cfg

BaseTable = declarative_base()

db_engine = create_engine(cfg.connection_string, echo=False)
SessionFactory = sessionmaker(bind=db_engine, autocommit=False, autoflush=False)


def get_db():
    db = SessionFactory()
    try:
        yield db
    finally:
        db.close()


def bootstrap_db():
    BaseTable.metadata.create_all(bind=db_engine)
