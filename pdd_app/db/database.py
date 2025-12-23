from sqlalchemy.engine import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DB_URL = 'postgresql://pdd_user:pdd_password@db:5432/pdd_db'

engine = create_engine(DB_URL)

SessionLocale = sessionmaker(engine)

Base = declarative_base()