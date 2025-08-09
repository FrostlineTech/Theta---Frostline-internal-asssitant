from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import os
from dotenv import load_dotenv
import datetime

# Load environment variables
load_dotenv()

# Database connection settings
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# Create database connection
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class TrainingCategory(Base):
    __tablename__ = "training_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    modules = relationship("TrainingModule", back_populates="category")

class TrainingModule(Base):
    __tablename__ = "training_modules"
    
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("training_categories.id"))
    title = Column(String, index=True)
    content = Column(Text)
    difficulty = Column(String)  # Beginner, Intermediate, Advanced
    
    category = relationship("TrainingCategory", back_populates="modules")
    questions = relationship("ModuleQuestion", back_populates="module")

class ModuleQuestion(Base):
    __tablename__ = "module_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("training_modules.id"))
    question = Column(Text)
    answer = Column(Text)
    options = Column(Text)  # JSON string of options
    
    module = relationship("TrainingModule", back_populates="questions")

class UserProgress(Base):
    __tablename__ = "user_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    module_id = Column(Integer, ForeignKey("training_modules.id"))
    completed = Column(Boolean, default=False)
    score = Column(Integer, default=0)
    completion_date = Column(DateTime, nullable=True)

# Create database tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Get database session
def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()
