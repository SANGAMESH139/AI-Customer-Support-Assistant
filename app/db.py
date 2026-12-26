
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DATABASE_URL = "sqlite:///./customer_support.db"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

if DATABASE_URL.startswith("postgresql"):
    try:
        with engine.connect():
            pass
    except SQLAlchemyError:
        DATABASE_URL = "sqlite:///./customer_support.db"
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
