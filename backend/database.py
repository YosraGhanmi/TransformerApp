from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql://postgres:root@localhost:5432/sacemcalc"
try:
    engine = create_engine(DATABASE_URL)
except:
    print("error in creating db engine")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()