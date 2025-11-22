# db/postgres_conn.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import POSTGRES_DSN
from models.document import Base

# echo=False to reduce logs; set True for debugging
engine = create_engine(POSTGRES_DSN, pool_pre_ping=True, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    # create tables if not exist
    Base.metadata.create_all(bind=engine)
