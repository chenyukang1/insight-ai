import uuid
from pgvector.sqlalchemy import VECTOR
from sqlalchemy import DATETIME, TEXT, UUID, Column, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Document(Base):
    __tablename__ = "document"
    id = Column(UUID(as_uuid = True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    file_name = Column(String(255), nullable=False)
    status = Column(String(20), default="processing")
    created_at = Column(DATETIME(timezone=True), server_default=func.now())

    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = "document_chunk"
    id = Column(UUID(as_uuid = True), primary_key=True, default=uuid.uuid4)
    doc_id = Column(UUID(as_uuid=True), ForeignKey("document.id", ondelete="CASCADE"))
    content = Column(TEXT, nullable=False)
    embedding = Column(VECTOR(1024), default="processing")
    meta_data = Column(JSONB)
    created_at = Column(DATETIME(timezone=True), server_default=func.now())
