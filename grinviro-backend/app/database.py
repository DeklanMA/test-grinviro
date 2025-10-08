# app/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")  

engine = create_engine(DB_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


def create_tables():
    from app import models  
    Base.metadata.create_all(bind=engine)

def drop_tables():
    from app import models
    Base.metadata.drop_all(bind=engine)
