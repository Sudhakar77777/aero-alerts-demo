import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError
from app.logger import logger

DB_PATH = os.getenv("DATABASE_PATH", "/app/db/customer_inventory.db")
logger.info(f"Using SQLite DB at: {DB_PATH}")


try:
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base = declarative_base()
except SQLAlchemyError as e:
    logger.error("Failed to initialize DB engine", exc_info=e)
    raise
