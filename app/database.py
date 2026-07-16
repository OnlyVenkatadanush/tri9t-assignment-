import datetime
from sqlalchemy import create_engine, Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = "sqlite:///./tri9t.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True)  # File name or slugified name
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class DocumentVersion(Base):
    __tablename__ = "document_versions"
    version_id = Column(String, primary_key=True)  # unique version id e.g. "v1", "v2"
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Node(Base):
    __tablename__ = "nodes"
    id = Column(String, primary_key=True)  # unique: e.g. {version_id}_{heading_number}
    version_id = Column(String, ForeignKey("document_versions.version_id"), nullable=False)
    heading = Column(String, nullable=False)  # full heading text e.g., "1. Device Overview"
    level = Column(Integer, nullable=False)  # heading depth, 1, 2, 3, etc.
    body_text = Column(Text, default="")
    parent_id = Column(String, ForeignKey("nodes.id"), nullable=True)
    content_hash = Column(String, nullable=False)  # SHA-256 content hash
    heading_path = Column(String, nullable=False)  # slash-separated path

class Selection(Base):
    __tablename__ = "selections"
    selection_id = Column(String, primary_key=True)  # UUID string
    name = Column(String, nullable=False)
    version_id = Column(String, ForeignKey("document_versions.version_id"), nullable=False)
    node_ids = Column(Text, nullable=False)  # JSON-serialized list of node IDs

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
