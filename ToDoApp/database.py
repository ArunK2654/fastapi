from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

'''
    Database file consist of Engine, Session and Base
'''

## engine -> to connect database
SQLALCHEMY_DATABASE_URL = "sqlite:///./todosapp.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args = {'check_same_thread': False} )

## Session -> like a database transaction manager
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

## Base -> parent class for all database models
Base = declarative_base()

