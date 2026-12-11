from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

def utcnow() -> datetime:
    return datetime.now(timezone.utc)

class KnowledgeArticle(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str
    category: str # billing | account | technical | security | how_to | ...
    content: str = Field(sa_column=Column(Text))
    source: str = "help_center" # useful for citations
    created_at: datetime = Field(default_factory=utcnow)

    chunks: list["KnowledgeChunk"] = Relationship(back_populates="article")


class KnowledgeChunk(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    article_id: UUID = Field(foreign_key="KnowledgeArticle.id", index=True)